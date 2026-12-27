from app.agent.meal_handler import (
    is_meal_request,
    generate_meal_plan,
    format_meal_plan
)
from app.guardian.allergens import unsupported_allergens
from uuid import UUID
from app.agent.profile import load_profile
from app.agent.constraints import (
    extract_constraints,
    merge_constraints
)
from app.guardian.runtime import (
    RuntimeGuardian,
    GuardianError
)

import asyncio
import json
import time

from google.genai import types

from app.agent.client import generate_response
from app.agent.config import MAX_TOOL_CALLS
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.consent import ConsentManager
from app.agent.policy import ToolPolicy, PolicyError
from app.agent.mcp_client import connect_mcp, MCPToolError
from app.agent.tool_registry import build_gemini_tools


async def run_genie(
    message: str,
    token: str,
    state,
    on_event=None
):

    started = time.perf_counter()
    trace = []
    total_tokens = 0
    model = None

    profile = await asyncio.to_thread(
        load_profile, token
    )

    if profile["id"] != state.user_id:
        raise PermissionError("Conversation access denied")

    user_id = UUID(profile["id"])

    if not ConsentManager.is_explicit_approval(message):

        state.clear_confirmation()

        incoming = await asyncio.to_thread(
            extract_constraints, message
        )

        state.constraints = merge_constraints(
            profile,
            state.constraints,
            incoming
        )

    state.add_message("user", message)

    def emit(event_type, data):
        if on_event is not None:
            on_event(event_type, data)

    emit("status", {
        "message": "Understanding your request"
    })

    def finish(reply):

        state.add_message("assistant", reply)

        return {
            "conversation_id": state.conversation_id,
            "reply": reply,
            "tool_trace": trace,
            "model": model,
            "total_tokens": total_tokens,
            "latency_ms": round(
                (time.perf_counter() - started) * 1000, 2
            ),
            "awaiting_confirmation": bool(
                state.pending_confirmation_id
            ),
            "confirmation_stage": state.confirmation_stage,
            "last_order_id": state.last_order_id
        }

    unknown = unsupported_allergens(
        state.constraints.get("allergens", [])
    )

    if unknown:

        state.clear_confirmation()

        names = ", ".join(sorted(unknown))

        return finish(
            f"I cannot verify the following allergen "
            f"restrictions using our food catalogue: {names}. "
            f"For your safety, I cannot recommend or place "
            f"an order under these unverified restrictions."
        )

    if is_meal_request(message):

        planner_started = time.perf_counter()

        result = await asyncio.to_thread(
            generate_meal_plan,
            user_id,
            state.constraints
        )

        planner_latency = round(
            (time.perf_counter() - planner_started) * 1000,
            2
        )

        trace.append({
            "tool": "smart_meal_planner",
            "latency_ms": planner_latency,
            "success": result["status"] == "SUCCESS",
            "source": "local_optimizer"
        })

        state.add_trace(
            "smart_meal_planner",
            planner_latency,
            result["status"] == "SUCCESS"
        )

        return finish(format_meal_plan(result))

    async with connect_mcp(token) as mcp:

        async def execute(name, arguments=None):

            emit("tool_start", {
                "tool": name
            })


            start = time.perf_counter()

            try:

                result = await mcp.call_tool(
                    name, arguments or {}
                )

                data = result["data"]

                if name in {"search_restaurants", "get_menu"}:

                    key = (
                        "results"
                        if name == "search_restaurants"
                        else "menu"
                    )

                    filtered = []

                    for item in data.get(key, []):

                        try:

                            await asyncio.to_thread(
                                RuntimeGuardian.validate_dish,
                                user_id,
                                item["dish_id"],
                                state.constraints
                            )

                            filtered.append(item)

                        except GuardianError:
                            continue

                    if key in data:

                        data[key] = filtered

                        if name == "search_restaurants":
                            data["count"] = len(filtered)
                        else:
                            data["matching_dishes"] = len(filtered)

                success = not bool(data.get("error"))

            except MCPToolError:

                data = {
                    "error": "Tool execution failed"
                }

                success = False

            latency = round(
                (time.perf_counter() - start) * 1000, 2
            )

            trace.append({
                "tool": name,
                "latency_ms": latency,
                "success": success
            })

            state.add_trace(name, latency, success)

            emit("tool_end", {
                "tool": name,
                "latency_ms": latency,
                "success": success
            })


            return data

        # Explicit checkout consent is handled by Python.
        if ConsentManager.can_place_order(
            message,
            state.pending_confirmation_id
        ):

            confirmation_id = state.pending_confirmation_id
            state.clear_confirmation()

            try:

                await asyncio.to_thread(
                    RuntimeGuardian.validate_cart,
                    user_id,
                    state.constraints
                )

            except GuardianError as error:

                return finish(
                    "Checkout blocked: " + str(error)
                )

            result = await execute(
                "place_order",
                {"confirmation_id": confirmation_id}
            )

            if result.get("status") == "SECOND_CONFIRMATION_REQUIRED":

                state.set_confirmation(
                    result["confirmation_id"],
                    stage=2
                )

                return finish(
                    f"Your total is Rs.{result['total']:.2f}. "
                    "This exceeds Rs.2000. "
                    "Please confirm again to place your order."
                )

            if result.get("status") == "PLACED":

                state.last_order_id = result["order_id"]

                return finish(
                    "Order placed successfully! "
                    f"Total: Rs.{result['total']:.2f}. "
                    f"Estimated delivery: "
                    f"{result['eta_minutes']} minutes. "
                    f"Order ID: {result['order_id']}"
                )

            return finish(
                "Unable to place the order. "
                "Please request a fresh order preview."
            )

        # Any other message invalidates pending chat approval.
        state.clear_confirmation()

        discovered_tools = await mcp.list_tools()

        # Gemini must not directly execute checkout.
        discovered_tools = [
            tool for tool in discovered_tools
            if tool["name"] != "place_order"
        ]

        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=build_gemini_tools(discovered_tools),
            temperature=0,
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    disable=True
                )
            )
        )

        contents = [
            types.Content(
                role="user" if item["role"] == "user" else "model",
                parts=[
                    types.Part.from_text(
                        text=item["content"]
                    )
                ]
            )
            for item in state.messages
        ]

        calls_used = 0

        for _ in range(MAX_TOOL_CALLS + 1):

            result = await asyncio.to_thread(
                generate_response,
                contents=contents,
                config=config
            )

            model = result["model"]
            total_tokens += result["total_tokens"] or 0

            response = result["response"]

            if not response.candidates:
                return finish("I could not generate a response.")

            content = response.candidates[0].content

            if content is None:
                return finish("Please try your request again.")

            # Preserve the original Gemini content,
            # including any function-call metadata.
            contents.append(content)

            calls = [
                part.function_call
                for part in content.parts or []
                if part.function_call
            ]

            if not calls:

                reply = response.text or (
                    "How can I help with your food order?"
                )

                return finish(reply)

            function_results = []

            for call in calls:

                if calls_used >= MAX_TOOL_CALLS:
                    return finish(
                        "I reached my action limit. "
                        "Please continue with a simpler request."
                    )

                calls_used += 1

                name = call.name
                arguments = dict(call.args or {})

                try:

                    arguments = ToolPolicy.validate(
                        name, arguments, state
                    )

                    if name == "add_to_cart":
                        state.clear_confirmation()

                    if name == "add_to_cart":

                        operation = arguments.get(
                            "operation", "add"
                        )

                        quantity = arguments.get(
                            "quantity", 1
                        )

                        if operation != "remove" and quantity > 0:

                            await asyncio.to_thread(
                                RuntimeGuardian.validate_dish,
                                user_id,
                                arguments["dish_id"],
                                state.constraints
                            )

                    if name == "preview_order":

                        await asyncio.to_thread(
                            RuntimeGuardian.validate_cart,
                            user_id,
                            state.constraints
                        )

                    data = await execute(name, arguments)

                except (PolicyError, GuardianError) as error:

                    data = {"error": str(error)}

                if (
                    name == "preview_order"
                    and data.get("status") == "AWAITING_CONFIRMATION"
                ):

                    state.set_confirmation(
                        data["confirmation_id"]
                    )

                    cart = data["cart"]

                    items = "\n".join(
                        f"- {item['dish_name']} x "
                        f"{item['quantity']}: "
                        f"Rs.{item['subtotal']:.2f}"
                        for item in cart["items"]
                    )

                    return finish(
                        f"Here is your order preview:\n{items}\n\n"
                        f"Total: Rs.{cart['total']:.2f}\n"
                        f"Estimated delivery: "
                        f"{cart['eta_minutes']} minutes.\n\n"
                        "Reply 'yes' to confirm your order."
                    )

                function_results.append(
                    types.Part.from_function_response(
                        name=name,
                        response={"result": data}
                    )
                )

            contents.append(
                types.Content(
                    role="user",
                    parts=function_results
                )
            )

        return finish(
            "Please continue with a simpler request."
        )

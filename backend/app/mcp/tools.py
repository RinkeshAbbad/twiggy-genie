from app.mcp.schemas import (
    CheckoutResponse,
    SearchResponse,
    MenuResponse,
    CartResponse,
    PreviewResponse,
    SecondConfirmationResponse,
    PlacedOrderResponse,
    TrackingResponse,
    ErrorResponse
)

from typing import Literal, Annotated

from pydantic import Field
from mcp.server.fastmcp.server import Context
from mcp.server.fastmcp.exceptions import ToolError

from app.mcp.server import mcp
from app.mcp.auth import authenticated_session, MCPAuthError

from app.services import (
    discovery, menu, cart, orders, tracking
)


def execute_tool(ctx, service, *args, **kwargs):

    request = ctx.request_context.request

    if request is None:
        raise ToolError("HTTP authentication required")

    authorization = request.headers.get(
        "authorization", ""
    )

    scheme, _, token = authorization.partition(" ")

    if scheme.lower() != "bearer" or not token:
        raise ToolError("Bearer token required")

    try:
        with authenticated_session(token) as (db, user):
            return service(db, user, *args, **kwargs)

    except (
        MCPAuthError,
        cart.CartError,
        orders.OrderError
    ) as error:
        raise ToolError(str(error)) from error


@mcp.tool()
def search_restaurants(
    ctx: Context,
    cuisine: str | None = None,
    max_price: Annotated[
        float | None, Field(gt=0)
    ] = None,
    max_eta: Annotated[
        int | None, Field(gt=0)
    ] = None,
    min_rating: Annotated[
        float | None, Field(ge=0, le=5)
    ] = None,
    min_spice: Annotated[
        int | None, Field(ge=0, le=5)
    ] = None,
    query: str | None = None,
    limit: Annotated[
        int, Field(ge=1, le=50)
    ] = 10,
) -> SearchResponse:
    """Find available dishes matching customer preferences,
    budget, cuisine, spice level and delivery time."""

    results = execute_tool(
        ctx,
        discovery.search_restaurants,
        cuisine=cuisine,
        max_price=max_price,
        max_eta=max_eta,
        min_rating=min_rating,
        min_spice=min_spice,
        query=query,
        limit=limit
    )

    return {
        "count": len(results),
        "results": results
    }


@mcp.tool()
def get_menu(
    ctx: Context,
    restaurant_id: str,
    max_price: Annotated[
        float | None, Field(gt=0)
    ] = None,
    max_eta: Annotated[
        int | None, Field(gt=0)
    ] = None,
) -> MenuResponse:
    """Retrieve a personalized, safety-filtered restaurant menu."""

    result = execute_tool(
        ctx,
        menu.get_menu,
        restaurant_id,
        max_price=max_price,
        max_eta=max_eta
    )

    if "error" in result:
        raise ToolError(result["error"])

    return MenuResponse.model_validate(result)


@mcp.tool()
def add_to_cart(
    ctx: Context,
    dish_id: str,
    quantity: Annotated[
        int, Field(ge=0, le=50)
    ] = 1,
    operation: Literal[
        "add", "set", "remove"
    ] = "add",
    max_budget: Annotated[
        float | None,
        Field(gt=0, le=1000000)
    ] = None,
) -> CartResponse:
    """Add, update or remove a dish from the authenticated cart.
    Dietary and allergen restrictions are enforced.
    Pass max_budget when the customer specifies a total spending limit.
    The cumulative cart total must remain within this limit."""

    return execute_tool(
        ctx,
        cart.add_to_cart,
        dish_id,
        quantity,
        operation,
        max_budget=max_budget
    )


@mcp.tool()
def view_cart(ctx: Context) -> CartResponse:
    """Retrieve cart items, total, ETA and safety status."""

    return execute_tool(
        ctx,
        cart.view_cart
    )


@mcp.tool()
def preview_order(
    ctx: Context,
    max_budget: Annotated[
        float | None,
        Field(gt=0, le=1000000)
    ] = None,
) -> PreviewResponse:
    """Preview the order and generate a confirmation ID.
    Show the summary and wait for customer approval."""

    return execute_tool(
        ctx,
        orders.preview_order,
        max_budget=max_budget
    )


@mcp.tool()
def place_order(
    ctx: Context,
    confirmation_id: str,
) -> CheckoutResponse:
    """Place an order after explicit customer confirmation.
    High-value orders require a second confirmation."""

    return execute_tool(
        ctx,
        orders.place_order,
        confirmation_id
    )


@mcp.tool()
def track_order(
    ctx: Context,
    order_id: str,
) -> TrackingResponse:
    """Track an order belonging to the authenticated customer."""

    return execute_tool(
        ctx,
        tracking.track_order,
        order_id
    )


@mcp.tool()
def cancel_order(
    ctx: Context,
    order_id: str,
) -> TrackingResponse:
    """Cancel an eligible order belonging to the customer."""

    return execute_tool(
        ctx,
        tracking.cancel_order,
        order_id
    )

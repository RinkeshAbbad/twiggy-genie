import asyncio
import json
import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.api.dependencies import get_commerce_user
from app.models.user import User
from app.agent.memory import conversation_store
from app.agent.orchestrator import run_genie


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/genie",
    tags=["Genie AI"]
)

active_conversations = set()


class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=4000
    )

    conversation_id: str | None = None


def get_conversation(payload, user):

    if payload.conversation_id is None:
        return conversation_store.create(str(user.id))

    try:
        return conversation_store.get(
            payload.conversation_id,
            str(user.id)
        )

    except PermissionError as error:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        ) from error


def get_token(request):

    authorization = request.headers.get(
        "authorization", ""
    )

    return authorization.partition(" ")[2]


def reserve_conversation(state):

    key = state.conversation_id

    if key in active_conversations:
        raise HTTPException(
            status_code=409,
            detail="A response is already in progress"
        )

    active_conversations.add(key)


@router.post("/chat")
async def chat(
    payload: ChatRequest,
    request: Request,
    user: User = Depends(get_commerce_user)
):

    state = get_conversation(payload, user)
    token = get_token(request)

    reserve_conversation(state)

    try:
        return await run_genie(
            payload.message,
            token,
            state
        )

    except Exception as error:

        logger.exception("Genie chat failed")

        raise HTTPException(
            status_code=503,
            detail="Genie is temporarily unavailable"
        ) from error

    finally:
        active_conversations.discard(
            state.conversation_id
        )


@router.post("/stream")
async def stream(
    payload: ChatRequest,
    request: Request,
    user: User = Depends(get_commerce_user)
):

    state = get_conversation(payload, user)
    token = get_token(request)

    reserve_conversation(state)

    queue = asyncio.Queue()

    def emit(event_type, data):
        queue.put_nowait((event_type, data))

    async def worker():

        try:

            result = await run_genie(
                payload.message,
                token,
                state,
                on_event=emit
            )

            emit("final", result)

        except asyncio.CancelledError:
            raise

        except Exception:

            logger.exception("Genie stream failed")

            emit("error", {
                "message": "Genie is temporarily unavailable"
            })

        finally:
            queue.put_nowait(None)

    def encode(event_type, data):

        return (
            f"event: {event_type}\n"
            f"data: {json.dumps(data, ensure_ascii=False)}\n\n"
        )

    async def events():

        task = asyncio.create_task(worker())

        try:

            yield encode("conversation", {
                "conversation_id": state.conversation_id
            })

            yield encode("status", {
                "message": "Genie is preparing your response"
            })

            while True:

                if await request.is_disconnected():
                    break

                try:
                    item = await asyncio.wait_for(
                        queue.get(),
                        timeout=10
                    )

                except asyncio.TimeoutError:
                    yield ": heartbeat\n\n"
                    continue

                if item is None:
                    break

                event_type, data = item

                yield encode(event_type, data)

        finally:

            task.cancel()

            await asyncio.gather(
                task,
                return_exceptions=True
            )

            active_conversations.discard(
                state.conversation_id
            )

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )

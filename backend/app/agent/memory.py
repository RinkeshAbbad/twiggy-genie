from dataclasses import dataclass, field
from datetime import datetime, timezone
from threading import RLock
from uuid import uuid4

from app.agent.config import MAX_HISTORY_MESSAGES


@dataclass
class ConversationState:

    conversation_id: str
    user_id: str

    messages: list = field(default_factory=list)
    constraints: dict = field(default_factory=dict)

    pending_confirmation_id: str | None = None
    confirmation_stage: int = 0

    last_order_id: str | None = None
    tool_trace: list = field(default_factory=list)

    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def add_message(self, role: str, content: str):

        if role not in {"user", "assistant"}:
            raise ValueError("Invalid message role")

        self.messages.append({
            "role": role,
            "content": content
        })

        self.messages = self.messages[
            -MAX_HISTORY_MESSAGES:
        ]

    def update_constraints(self, constraints: dict):

        self.constraints.update({
            key: value
            for key, value in constraints.items()
            if value is not None
        })

    def set_confirmation(
        self,
        confirmation_id: str,
        stage: int = 1
    ):

        self.pending_confirmation_id = confirmation_id
        self.confirmation_stage = stage

    def clear_confirmation(self):

        self.pending_confirmation_id = None
        self.confirmation_stage = 0

    def add_trace(
        self,
        tool_name: str,
        latency_ms: float,
        success: bool
    ):

        self.tool_trace.append({
            "tool": tool_name,
            "latency_ms": latency_ms,
            "success": success,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        })

        self.tool_trace = self.tool_trace[-100:]


class ConversationStore:

    def __init__(self):

        self._conversations = {}
        self._lock = RLock()

    def create(self, user_id: str):

        with self._lock:

            conversation = ConversationState(
                conversation_id=str(uuid4()),
                user_id=str(user_id)
            )

            self._conversations[
                conversation.conversation_id
            ] = conversation

            return conversation

    def get(
        self,
        conversation_id: str,
        user_id: str
    ):

        with self._lock:

            conversation = self._conversations.get(
                conversation_id
            )

            if (
                conversation is None
                or conversation.user_id != str(user_id)
            ):
                raise PermissionError(
                    "Conversation not found"
                )

            return conversation

    def delete(
        self,
        conversation_id: str,
        user_id: str
    ):

        with self._lock:

            self.get(conversation_id, user_id)

            del self._conversations[
                conversation_id
            ]


conversation_store = ConversationStore()

from collections import OrderedDict
from threading import RLock
from time import monotonic

from google.genai import types


MAX_CONVERSATIONS = 500
MAX_HISTORY_TURNS = 10
SESSION_TTL_SECONDS = 3600


class ConversationMemory:

    def __init__(self):

        self._sessions = OrderedDict()
        self._lock = RLock()

    def _key(
        self,
        user_id: str,
        conversation_id: str
    ):

        return user_id, conversation_id

    def _cleanup(self):

        now = monotonic()

        expired = [
            key
            for key, session in self._sessions.items()
            if now - session["updated_at"]
            > SESSION_TTL_SECONDS
        ]

        for key in expired:

            self._sessions.pop(key, None)

    def get_history(
        self,
        user_id: str,
        conversation_id: str
    ) -> list:

        key = self._key(
            user_id,
            conversation_id
        )

        with self._lock:

            self._cleanup()

            session = self._sessions.get(key)

            if session is None:

                return []

            session["updated_at"] = monotonic()

            self._sessions.move_to_end(key)

            return [
                content.model_copy(deep=True)
                for turn in session["turns"]
                for content in turn
            ]

    def save_turn(
        self,
        user_id: str,
        conversation_id: str,
        contents: list[types.Content]
    ):

        key = self._key(
            user_id,
            conversation_id
        )

        with self._lock:

            self._cleanup()

            if key not in self._sessions:

                self._sessions[key] = {
                    "turns": [],
                    "updated_at": monotonic()
                }

            session = self._sessions[key]

            session["turns"].append([
                content.model_copy(deep=True)
                for content in contents
            ])

            session["turns"] = (
                session["turns"][-MAX_HISTORY_TURNS:]
            )

            session["updated_at"] = monotonic()

            self._sessions.move_to_end(key)

            while len(self._sessions) > MAX_CONVERSATIONS:

                self._sessions.popitem(last=False)

    def clear(
        self,
        user_id: str,
        conversation_id: str
    ):

        key = self._key(
            user_id,
            conversation_id
        )

        with self._lock:

            self._sessions.pop(key, None)


conversation_memory = ConversationMemory()
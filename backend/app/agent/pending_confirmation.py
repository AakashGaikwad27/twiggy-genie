from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from threading import RLock


MAX_PENDING_CONFIRMATIONS = 500


@dataclass
class PendingConfirmation:

    user_id: str
    conversation_id: str
    confirmation_id: str
    preview: dict
    expires_at: datetime
    requires_extra_confirmation: bool
    first_confirmation_received: bool = False


class PendingConfirmationStore:

    def __init__(self):

        self._pending = {}
        self._lock = RLock()

    def _key(self, user_id, conversation_id):

        return user_id, conversation_id

    def _cleanup(self):

        now = datetime.now(timezone.utc)

        expired_keys = [
            key
            for key, pending in self._pending.items()
            if pending.expires_at <= now
        ]

        for key in expired_keys:

            self._pending.pop(key, None)

    def save(
        self,
        user_id: str,
        conversation_id: str,
        preview: dict
    ) -> PendingConfirmation:

        expires_at = datetime.fromisoformat(
            preview["expires_at"].replace(
                "Z",
                "+00:00"
            )
        )

        if expires_at.tzinfo is None:

            expires_at = expires_at.replace(
                tzinfo=timezone.utc
            )

        if expires_at <= datetime.now(timezone.utc):

            raise ValueError(
                "Order confirmation has expired."
            )

        pending = PendingConfirmation(
            user_id=user_id,
            conversation_id=conversation_id,
            confirmation_id=preview["confirmation_id"],
            preview=deepcopy(preview),
            expires_at=expires_at,
            requires_extra_confirmation=bool(
                preview.get(
                    "requires_extra_confirmation",
                    False
                )
            )
        )

        key = self._key(
            user_id,
            conversation_id
        )

        with self._lock:

            self._cleanup()

            # Replace older previews belonging to this user.
            old_keys = [
                existing_key
                for existing_key in self._pending
                if existing_key[0] == user_id
            ]

            for old_key in old_keys:

                self._pending.pop(old_key, None)

            self._pending[key] = pending

            while len(self._pending) > MAX_PENDING_CONFIRMATIONS:

                oldest_key = next(
                    iter(self._pending)
                )

                self._pending.pop(oldest_key)

        return deepcopy(pending)

    def get(
        self,
        user_id: str,
        conversation_id: str
    ) -> PendingConfirmation | None:

        key = self._key(
            user_id,
            conversation_id
        )

        with self._lock:

            self._cleanup()

            pending = self._pending.get(key)

            return deepcopy(pending)

    def mark_first_confirmation(
        self,
        user_id: str,
        conversation_id: str,
        confirmation_id: str
    ) -> bool:

        key = self._key(
            user_id,
            conversation_id
        )

        with self._lock:

            self._cleanup()

            pending = self._pending.get(key)

            if not pending:

                return False

            if pending.confirmation_id != confirmation_id:

                return False

            if not pending.requires_extra_confirmation:

                return False

            if pending.first_confirmation_received:

                return False

            pending.first_confirmation_received = True

            return True

    def consume(
        self,
        user_id: str,
        conversation_id: str,
        confirmation_id: str
    ) -> PendingConfirmation | None:

        key = self._key(
            user_id,
            conversation_id
        )

        with self._lock:

            self._cleanup()

            pending = self._pending.get(key)

            if not pending:

                return None

            if pending.confirmation_id != confirmation_id:

                return None

            if (
                pending.requires_extra_confirmation
                and not pending.first_confirmation_received
            ):

                return None

            return deepcopy(
                self._pending.pop(key)
            )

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

            self._pending.pop(key, None)

    def clear_user(self, user_id: str):

        with self._lock:

            keys = [
                key
                for key in self._pending
                if key[0] == user_id
            ]

            for key in keys:

                self._pending.pop(key, None)


pending_confirmations = PendingConfirmationStore()
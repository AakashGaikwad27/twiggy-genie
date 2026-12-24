from contextlib import asynccontextmanager
from threading import RLock


class ChatBusyError(RuntimeError):

    pass


class RequestGuard:

    def __init__(self):

        self._active_users = set()

        self._lock = RLock()

    @asynccontextmanager
    async def acquire(self, user_id: str):

        with self._lock:

            if user_id in self._active_users:

                raise ChatBusyError(
                    "Another chat request is already processing."
                )

            self._active_users.add(user_id)

        try:

            yield

        finally:

            with self._lock:

                self._active_users.discard(user_id)


request_guard = RequestGuard()
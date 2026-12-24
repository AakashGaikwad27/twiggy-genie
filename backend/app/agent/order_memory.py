from collections import OrderedDict
from threading import RLock


MAX_USERS = 500


class OrderMemory:

    def __init__(self):

        self._orders = OrderedDict()
        self._lock = RLock()

    def save(self, user_id: str, order_id: str):

        with self._lock:

            self._orders[user_id] = order_id

            self._orders.move_to_end(user_id)

            while len(self._orders) > MAX_USERS:

                self._orders.popitem(last=False)

    def get(self, user_id: str) -> str | None:

        with self._lock:

            order_id = self._orders.get(user_id)

            if order_id is not None:

                self._orders.move_to_end(user_id)

            return order_id

    def clear(self, user_id: str):

        with self._lock:

            self._orders.pop(user_id, None)


order_memory = OrderMemory()
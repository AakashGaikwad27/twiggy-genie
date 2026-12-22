from enum import Enum


class OrderStatus(str, Enum):

    PLACED = "PLACED"

    ACCEPTED = "ACCEPTED"

    PREPARING = "PREPARING"

    OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY"

    DELIVERED = "DELIVERED"

    CANCELLED = "CANCELLED"
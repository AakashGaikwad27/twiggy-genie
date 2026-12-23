from typing import Annotated

from pydantic import Field, StrictBool

from app.mcp.server import mcp
from app.mcp.auth import authenticated_user_session

from app.services.restaurant_service import (
    search_restaurants as search_restaurants_service
)

from app.services.menu_service import (
    get_menu as get_menu_service
)

from app.services.cart_service import (
    add_to_cart as add_to_cart_service,
    view_cart as view_cart_service
)

from app.services.order_service import (
    preview_order as preview_order_service,
    place_order as place_order_service,
    track_order as track_order_service,
    cancel_order as cancel_order_service
)


@mcp.tool(
    name="search_restaurants",
    description=(
        "Search restaurants in the authenticated user's city. "
        "Automatically respect dietary preferences, allergens "
        "and budget. Supports cuisine, price, rating, spice "
        "level and delivery ETA filters."
    )
)
def search_restaurants(
    query: str | None = None,
    cuisine: str | None = None,
    max_price: Annotated[int, Field(gt=0)] | None = None,
    min_rating: Annotated[float, Field(ge=0, le=5)] = 0,
    max_eta: Annotated[int, Field(gt=0)] | None = None,
    min_spice: Annotated[int, Field(ge=0, le=5)] = 0,
    limit: Annotated[int, Field(ge=1, le=50)] = 10
) -> dict:

    with authenticated_user_session() as (db, user):

        restaurants = search_restaurants_service(
            db=db,
            user=user,
            query=query,
            cuisine=cuisine,
            max_price=max_price,
            min_rating=min_rating,
            max_eta=max_eta,
            min_spice=min_spice,
            limit=limit
        )

        return {
            "city": user.city,
            "diet": user.diet,
            "allergens": user.allergens,
            "budget": user.budget,
            "count": len(restaurants),
            "restaurants": restaurants
        }


@mcp.tool(
    name="get_menu",
    description=(
        "Retrieve the menu of a restaurant. "
        "By default, return only dishes compatible with "
        "the authenticated user's diet, allergens and budget. "
        "Incompatible dishes must not be recommended or ordered."
    )
)
def get_menu(
    restaurant_id: Annotated[
        str, Field(min_length=1, max_length=36)
    ],
    compatible_only: bool = True,
    max_price: Annotated[int, Field(gt=0)] | None = None
) -> dict:

    with authenticated_user_session() as (db, user):

        return get_menu_service(
            db=db,
            user=user,
            restaurant_id=restaurant_id,
            compatible_only=compatible_only,
            max_price=max_price
        )


@mcp.tool(
    name="add_to_cart",
    description=(
        "Add a selected dish to the authenticated user's cart. "
        "Use a valid dish ID obtained from restaurant search "
        "or menu retrieval. "
        "Automatically enforce dietary restrictions, allergens, "
        "restaurant availability and total cart budget. "
        "This operation does not place an order."
    )
)
def add_to_cart(
    dish_id: Annotated[
        str, Field(min_length=1, max_length=36)
    ],
    quantity: Annotated[
        int, Field(ge=1, le=20)
    ] = 1
) -> dict:

    with authenticated_user_session() as (db, user):

        return add_to_cart_service(
            db=db,
            user=user,
            dish_id=dish_id,
            quantity=quantity
        )


@mcp.tool(
    name="view_cart",
    description=(
        "Retrieve the authenticated user's current shopping cart. "
        "Returns selected dishes, quantities, prices, total amount, "
        "remaining budget, safety warnings and checkout eligibility."
    )
)
def view_cart() -> dict:

    with authenticated_user_session() as (db, user):

        return view_cart_service(
            db=db,
            user=user
        )


@mcp.tool(
    name="preview_order",
    description=(
        "Generate an order preview for the authenticated user's cart. "
        "Returns selected items, total price, delivery address, "
        "estimated delivery time and an expiring confirmation ID. "
        "This tool does not place an order. "
        "Present the complete preview to the user and wait for "
        "explicit confirmation before calling place_order. "
        "If extra confirmation is required, ask the user again."
    )
)
def preview_order() -> dict:

    with authenticated_user_session() as (db, user):

        return preview_order_service(
            db=db,
            user=user
        )


@mcp.tool(
    name="place_order",
    description=(
        "Place an order using a valid, unused confirmation ID "
        "returned by preview_order. "
        "Only call this tool after the user has explicitly approved "
        "the current order preview. "
        "Never assume confirmation or generate it yourself. "
        "For orders requiring extra confirmation, obtain a separate "
        "explicit approval from the user. "
        "Expired, reused or invalid confirmation IDs are rejected."
    )
)
def place_order(
    confirmation_id: Annotated[
        str, Field(min_length=20, max_length=64)
    ],
    confirmed: StrictBool = False,
    extra_confirmed: StrictBool = False
) -> dict:

    with authenticated_user_session() as (db, user):

        return place_order_service(
            db=db,
            user=user,
            confirmation_id=confirmation_id,
            confirmed=confirmed,
            extra_confirmed=extra_confirmed
        )


@mcp.tool(
    name="track_order",
    description=(
        "Track an existing order belonging to the authenticated user. "
        "Returns the current delivery status, ordered items, "
        "total amount, estimated delivery time, delivery timeline "
        "and cancellation eligibility. "
        "Use the order ID returned by place_order. "
        "Never invent an order ID."
    )
)
def track_order(
    order_id: Annotated[
        str, Field(min_length=1, max_length=36)
    ]
) -> dict:

    with authenticated_user_session() as (db, user):

        return track_order_service(
            db=db,
            user=user,
            order_id=order_id
        )


@mcp.tool(
    name="cancel_order",
    description=(
        "Cancel an existing order belonging to the authenticated user. "
        "Only call this tool when the user explicitly requests "
        "cancellation of the specified order. "
        "Cancellation is permitted only during eligible early "
        "order stages. "
        "Delivered, preparing, out-for-delivery and previously "
        "cancelled orders cannot be cancelled."
    )
)
def cancel_order(
    order_id: Annotated[
        str, Field(min_length=1, max_length=36)
    ]
) -> dict:

    with authenticated_user_session() as (db, user):

        return cancel_order_service(
            db=db,
            user=user,
            order_id=order_id
        )
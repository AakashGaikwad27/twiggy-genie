from typing import Annotated, Literal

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
    view_cart as view_cart_service
)

from app.services.cart_operations import manage_cart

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
        "Respect dietary preferences, allergens and budget. "
        "Supports cuisine, price, rating, spice and ETA filters."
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
        "Retrieve a restaurant menu. By default return "
        "only dishes compatible with the user's diet, "
        "allergens and budget."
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
        "Manage the authenticated user's shopping cart. "
        "Supported operations: add, set_quantity, remove, clear. "
        "Use add to increase an item's quantity. "
        "Use set_quantity to replace its existing quantity. "
        "Use remove to delete a selected dish. "
        "Use clear to empty the entire cart. "
        "Dish ID is required except for clear. "
        "Never invent dish IDs. "
        "Only modify the cart when the user requests it. "
        "Dietary, allergen and budget restrictions are enforced. "
        "This tool does not place an order."
    )
)
def add_to_cart(
    dish_id: Annotated[
        str, Field(min_length=1, max_length=36)
    ] | None = None,

    quantity: Annotated[
        int, Field(ge=1, le=20)
    ] = 1,

    operation: Literal[
        "add",
        "set_quantity",
        "remove",
        "clear"
    ] = "add"

) -> dict:

    with authenticated_user_session() as (db, user):

        return manage_cart(
            db=db,
            user=user,
            operation=operation,
            dish_id=dish_id,
            quantity=quantity
        )


@mcp.tool(
    name="view_cart",
    description=(
        "Retrieve the authenticated user's shopping cart, "
        "including dishes, quantities, total amount, "
        "remaining budget and checkout eligibility."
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
        "Generate an order preview with items, total price, "
        "delivery address, ETA and expiring confirmation ID. "
        "Present the complete preview and wait for explicit "
        "customer approval. This tool does not place an order."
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
        "Place an order using a valid unused confirmation ID. "
        "Requires explicit customer approval after preview. "
        "High-value orders require separate extra approval. "
        "Never invent or reuse confirmation IDs."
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
        "Track an order belonging to the authenticated user. "
        "Returns status, items, total amount, delivery timeline "
        "and cancellation eligibility. Never invent order IDs."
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
        "Cancel an order belonging to the authenticated user. "
        "Only when explicitly requested by the user. "
        "Cancellation is allowed only during eligible early stages."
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
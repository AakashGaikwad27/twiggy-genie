from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.dish import Dish
from app.models.restaurant import Restaurant
from app.models.user import User

from app.services.food_safety import (
    is_diet_compatible,
    get_allergen_conflicts
)

def set_cart_quantity(
    db: Session,
    user: User,
    dish_id: str,
    quantity: int
):

    if quantity < 1 or quantity > 20:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be between 1 and 20"
        )

    cart = get_cart(db, user)

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    item = db.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == dish_id
        )
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Item not found in cart"
        )

    dish = db.get(Dish, dish_id)

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    if quantity == item.quantity:
        return view_cart(db, user)

    # Allow reductions even when the cart has warnings.
    if quantity < item.quantity:

        item.quantity = quantity

        db.commit()

        return view_cart(db, user)

    # Reuse existing safety validations for increases.
    additional_quantity = quantity - item.quantity

    return add_to_cart(
        db=db,
        user=user,
        dish_id=dish_id,
        quantity=additional_quantity
    )

def get_cart(db: Session, user: User):

    return db.scalar(
        select(Cart).where(
            Cart.user_id == user.id
        )
    )


def view_cart(db: Session, user: User):

    cart = get_cart(db, user)

    if not cart:
        return {
            "cart_id": None,
            "restaurant_id": None,
            "items": [],
            "total_quantity": 0,
            "total_amount": 0,
            "budget": user.budget,
            "remaining_budget": user.budget,
            "can_checkout": False,
            "warnings": []
        }

    rows = db.execute(
        select(CartItem, Dish)
        .join(Dish, CartItem.dish_id == Dish.id)
        .where(CartItem.cart_id == cart.id)
    ).all()

    items = []
    warnings = []
    total_amount = 0
    total_quantity = 0

    restaurant = (
        db.get(Restaurant, cart.restaurant_id)
        if cart.restaurant_id else None
    )

    for item, dish in rows:

        subtotal = dish.price * item.quantity

        total_amount += subtotal
        total_quantity += item.quantity

        diet_ok = is_diet_compatible(
            dish,
            user.diet
        )

        conflicts = get_allergen_conflicts(
            dish,
            user.allergens
        )

        if not diet_ok:
            warnings.append(
                f"{dish.name}: dietary restriction"
            )

        if conflicts:
            warnings.append(
                f"{dish.name}: allergen conflict"
            )

        items.append({
            "dish_id": dish.id,
            "name": dish.name,
            "quantity": item.quantity,
            "unit_price": dish.price,
            "subtotal": subtotal,
            "diet_compatible": diet_ok,
            "allergen_conflicts": conflicts
        })

    if total_amount > user.budget:
        warnings.append("Cart exceeds budget")

    if items and (
        not restaurant
        or not restaurant.is_open
        or restaurant.city != user.city
    ):
        warnings.append("Restaurant unavailable")

    return {
        "cart_id": cart.id,
        "restaurant_id": cart.restaurant_id,
        "restaurant_name": (
            restaurant.name if restaurant else None
        ),
        "items": items,
        "total_quantity": total_quantity,
        "total_amount": total_amount,
        "budget": user.budget,
        "remaining_budget": user.budget - total_amount,
        "can_checkout": bool(items) and not warnings,
        "warnings": warnings
    }


def add_to_cart(
    db: Session,
    user: User,
    dish_id: str,
    quantity: int = 1
):

    if quantity < 1 or quantity > 20:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be between 1 and 20"
        )

    dish = db.get(Dish, dish_id)

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    restaurant = db.get(
        Restaurant,
        dish.restaurant_id
    )

    if not restaurant or restaurant.city != user.city:
        raise HTTPException(
            status_code=400,
            detail="Restaurant unavailable in your city"
        )

    if not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is closed"
        )

    if not is_diet_compatible(dish, user.diet):
        raise HTTPException(
            status_code=400,
            detail="Dish violates dietary preferences"
        )

    conflicts = get_allergen_conflicts(
        dish,
        user.allergens
    )

    if conflicts:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Allergen restriction violated",
                "allergens": conflicts
            }
        )

    cart = get_cart(db, user)

    if cart and cart.restaurant_id not in (
        None,
        restaurant.id
    ):
        raise HTTPException(
            status_code=409,
            detail="Cart contains items from another restaurant"
        )

    current_cart = view_cart(db, user)

    if current_cart["warnings"]:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Resolve existing cart warnings first",
                "warnings": current_cart["warnings"]
            }
        )

    new_total = (
        current_cart["total_amount"]
        + dish.price * quantity
    )

    if new_total > user.budget:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Cart exceeds budget",
                "budget": user.budget,
                "attempted_total": new_total
            }
        )

    if not cart:
        cart = Cart(
            user_id=user.id,
            restaurant_id=restaurant.id
        )

        db.add(cart)
        db.flush()

    cart.restaurant_id = restaurant.id

    item = db.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == dish.id
        )
    )

    if item:

        if item.quantity + quantity > 20:
            raise HTTPException(
                status_code=400,
                detail="Maximum quantity is 20 per dish"
            )

        item.quantity += quantity

    else:
        db.add(
            CartItem(
                cart_id=cart.id,
                dish_id=dish.id,
                quantity=quantity
            )
        )

    db.commit()

    return view_cart(db, user)


def remove_from_cart(
    db: Session,
    user: User,
    dish_id: str
):

    cart = get_cart(db, user)

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    item = db.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.dish_id == dish_id
        )
    )

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Item not found in cart"
        )

    db.delete(item)
    db.flush()

    remaining = db.scalar(
        select(CartItem.id)
        .where(CartItem.cart_id == cart.id)
        .limit(1)
    )

    if remaining is None:
        cart.restaurant_id = None

    db.commit()

    return view_cart(db, user)


def clear_cart(db: Session, user: User):

    cart = get_cart(db, user)

    if cart:

        items = db.scalars(
            select(CartItem).where(
                CartItem.cart_id == cart.id
            )
        ).all()

        for item in items:
            db.delete(item)

        cart.restaurant_id = None

        db.commit()

    return view_cart(db, user)
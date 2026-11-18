from decimal import Decimal

from app.extensions import db
from app.models.cart import Cart, CartItem
from app.models.product import Product


def get_or_create_cart(user_id):
    cart = Cart.query.filter_by(user_id=user_id).first()
    if not cart:
        cart = Cart(user_id=user_id)
        db.session.add(cart)
        db.session.commit()
    return cart


def add_to_cart(user_id, product_id, quantity):
    cart = get_or_create_cart(user_id)
    product = Product.query.get(product_id)
    if not product or not product.is_active:
        raise ValueError("Product not available.")
    qty = max(1, int(quantity))
    if product.stock < qty:
        raise ValueError("Insufficient product stock.")

    item = CartItem.query.filter_by(cart_id=cart.id, product_id=product_id).first()
    if item:
        new_quantity = item.quantity + qty
        if product.stock < new_quantity:
            raise ValueError("Insufficient product stock for requested quantity.")
        item.quantity = new_quantity
    else:
        item = CartItem(cart_id=cart.id, product_id=product_id, quantity=qty)
        db.session.add(item)
    db.session.commit()
    return cart


def update_cart_item(user_id, item_id, quantity):
    cart = get_or_create_cart(user_id)
    item = CartItem.query.filter_by(id=item_id, cart_id=cart.id).first()
    if not item:
        raise ValueError("Cart item not found.")
    qty = max(1, int(quantity))
    if item.product.stock < qty:
        raise ValueError("Insufficient product stock.")
    item.quantity = qty
    db.session.commit()
    return cart


def remove_cart_item(user_id, item_id):
    cart = get_or_create_cart(user_id)
    item = CartItem.query.filter_by(id=item_id, cart_id=cart.id).first()
    if not item:
        raise ValueError("Cart item not found.")
    db.session.delete(item)
    db.session.commit()
    return cart


def get_cart_summary(user_id):
    cart = get_or_create_cart(user_id)
    items = []
    total = Decimal("0")
    for item in cart.items:
        if item.product is None:
            continue
        line_total = item.product.price * item.quantity
        total += line_total
        items.append({
            "id": item.id,
            "product_id": item.product_id,
            "product_name": item.product.name,
            "image_url": item.product.image_url,
            "quantity": item.quantity,
            "unit_price": float(item.product.price),
            "line_total": float(line_total),
        })
    return {"items": items, "subtotal": float(total), "total": float(total)}

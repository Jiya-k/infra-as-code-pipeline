from decimal import Decimal

from app.extensions import db
from app.models.cart import Cart, CartItem
from app.models.order import Order, OrderItem, OrderStatusHistory

VALID_STATUS_TRANSITIONS = {
    "pending": ["confirmed", "cancelled"],
    "confirmed": ["processing", "cancelled"],
    "processing": ["shipped", "cancelled"],
    "shipped": ["delivered", "cancelled"],
    "delivered": [],
    "cancelled": [],
}


def create_order_from_cart(user_id, payload):
    cart = Cart.query.filter_by(user_id=user_id).first()
    if not cart or not cart.items:
        raise ValueError("Cart is empty.")

    items = []
    total = Decimal("0")
    for item in cart.items:
        if not item.product or not item.product.is_active:
            raise ValueError(f"Product {item.product_id} is no longer available.")
        if item.quantity > item.product.stock:
            raise ValueError(f"Not enough stock for product {item.product.name}.")
        line_total = Decimal(str(item.product.price)) * item.quantity
        total += line_total
        items.append((item, line_total))

    order = Order(
        user_id=user_id,
        status="pending",
        total_amount=total,
        payment_method=payload.get("payment_method", "cash_on_delivery"),
        shipping_name=payload["shipping_name"],
        shipping_address=payload["shipping_address"],
        shipping_city=payload["shipping_city"],
        shipping_postal_code=payload["shipping_postal_code"],
        shipping_country=payload["shipping_country"],
    )
    db.session.add(order)
    db.session.flush()

    for item, line_total in items:
        product = item.product
        product.stock -= item.quantity
        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=item.quantity,
            unit_price=product.price,
            total_price=line_total,
        )
        db.session.add(order_item)
        db.session.delete(item)
    history = OrderStatusHistory(order_id=order.id, status="pending", note="Order placed")
    db.session.add(history)
    db.session.commit()
    return order


def get_user_orders(user_id):
    return Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()


def get_order_details(order_id, user_id=None):
    q = Order.query.filter_by(id=order_id)
    if user_id is not None:
        q = q.filter_by(user_id=user_id)
    return q.first()


def update_order_status(order, new_status, note=None):
    current_status = order.status
    if new_status not in VALID_STATUS_TRANSITIONS.get(current_status, []):
        if current_status == new_status:
            return order
        raise ValueError(f"Invalid status transition from {current_status} to {new_status}.")
    order.status = new_status
    db.session.add(OrderStatusHistory(order_id=order.id, status=new_status, note=note))
    db.session.commit()
    return order


def get_all_orders():
    return Order.query.order_by(Order.created_at.desc()).all()

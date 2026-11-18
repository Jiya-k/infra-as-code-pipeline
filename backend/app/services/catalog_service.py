from decimal import Decimal

from app.extensions import db
from app.models.category import Category
from app.models.product import Product


def list_categories():
    return Category.query.order_by(Category.name.asc()).all()


def create_category(data):
    category = Category(name=data["name"].strip(), slug=data["slug"].strip(), description=data.get("description"))
    db.session.add(category)
    db.session.commit()
    return category


def list_products(query=None, category_id=None, min_price=None, max_price=None, page=1, per_page=12):
    q = Product.query.filter_by(is_active=True)
    if query:
        search = "%{}%".format(query.lower())
        q = q.filter(db.func.lower(Product.name).like(search) | db.func.lower(Product.description).like(search))
    if category_id:
        q = q.filter(Product.category_id == category_id)
    if min_price is not None:
        q = q.filter(Product.price >= Decimal(str(min_price)))
    if max_price is not None:
        q = q.filter(Product.price <= Decimal(str(max_price)))
    return q.order_by(Product.name.asc()).paginate(page=page, per_page=per_page, error_out=False)


def get_product_by_id(product_id):
    return Product.query.filter_by(id=product_id, is_active=True).first()


def create_product(data):
    product = Product(
        name=data["name"].strip(),
        slug=data["slug"].strip(),
        description=data["description"],
        price=Decimal(str(data["price"])),
        stock=int(data["stock"]),
        image_url=data.get("image_url"),
        category_id=int(data["category_id"]),
        is_active=data.get("is_active", True),
    )
    db.session.add(product)
    db.session.commit()
    return product


def update_product(product, data):
    if "name" in data:
        product.name = data["name"].strip()
    if "description" in data:
        product.description = data["description"]
    if "price" in data:
        product.price = Decimal(str(data["price"]))
    if "stock" in data:
        product.stock = int(data["stock"])
    if "image_url" in data:
        product.image_url = data["image_url"]
    if "category_id" in data:
        product.category_id = int(data["category_id"])
    if "is_active" in data:
        product.is_active = bool(data["is_active"])
    db.session.commit()
    return product


def delete_product(product):
    product.is_active = False
    db.session.commit()
    return product

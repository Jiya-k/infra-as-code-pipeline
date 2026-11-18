from marshmallow import Schema, fields, validate


class CategorySchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=1, max=120))
    slug = fields.String(required=True, validate=validate.Length(min=1, max=120))
    description = fields.String(load_default=None, allow_none=True)


class ProductSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=1, max=200))
    slug = fields.String(required=True, validate=validate.Length(min=1, max=220))
    description = fields.String(required=True)
    price = fields.Decimal(required=True, as_string=False)
    stock = fields.Integer(required=True, validate=validate.Range(min=0))
    image_url = fields.String(load_default=None, allow_none=True)
    category_id = fields.Integer(required=True)
    is_active = fields.Boolean(load_default=True)

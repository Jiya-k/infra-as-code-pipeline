from marshmallow import Schema, fields


class CheckoutSchema(Schema):
    shipping_name = fields.String(required=True)
    shipping_address = fields.String(required=True)
    shipping_city = fields.String(required=True)
    shipping_postal_code = fields.String(required=True)
    shipping_country = fields.String(required=True)
    payment_method = fields.String(load_default="cash_on_delivery")

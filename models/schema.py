from marshmallow import Schema, fields, validate


class StudentSchema(Schema):
    name = fields.String(
        required=True,
        validate=validate.Length(min=2, max=100)
    )

    email = fields.Email(required=True)

    age = fields.Integer(
        required=True,
        validate=validate.Range(min=16, max=100)
    )

    department = fields.String(
        required=True,
        validate=validate.Length(min=2, max=100)
    )
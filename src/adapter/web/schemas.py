from apiflask import Schema, fields
from apiflask.validators import Length

class CreateTodoSchema(Schema):
    title = fields.String(required=True, validate=Length(min=1))

class UpdateTodoSchema(Schema):
    title = fields.String(required=False, validate=Length(min=1), allow_none=True)
    completed = fields.Boolean(required=False, allow_none=True)

class TodoResponseSchema(Schema):
    id = fields.String(required=True)
    title = fields.String(required=True)
    completed = fields.Boolean(required=True)

class TodoListResponseSchema(Schema):
    todos = fields.List(fields.Nested(TodoResponseSchema), required=True)
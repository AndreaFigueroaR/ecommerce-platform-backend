from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

RFC7807_SCHEMA = {
    "type": "object",
    "required": ["type", "title", "status", "detail", "instance"],
    "properties": {
        "type": {"type": "string", "example": "about:blank"},
        "title": {"type": "string", "example": "Bad Request"},
        "status": {"type": "integer", "example": 400},
        "detail": {"type": "string", "example": "Validation error"},
        "instance": {"type": "string", "example": "/products"},
    },
}

ERROR_RESPONSES = {
    "400": {
        "description": "Bad Request",
        "content": {"application/problem+json": {"schema": RFC7807_SCHEMA}},
    },
    "404": {
        "description": "Not Found",
        "content": {"application/problem+json": {"schema": RFC7807_SCHEMA}},
    },
    "500": {
        "description": "Internal Server Error",
        "content": {"application/problem+json": {"schema": RFC7807_SCHEMA}},
    },
}


def custom_openapi(app: FastAPI):
    """Sobrescribe app.openapi() para eliminar 422 y agregar errores RFC 7807."""

    def openapi_schema():
        if app.openapi_schema:
            return app.openapi_schema

        schema = get_openapi(
            title=app.title,
            version=app.version,
            routes=app.routes,
        )

        for path in schema.get("paths", {}).values():
            for operation in path.values():
                responses = operation.get("responses", {})
                responses.pop("422", None)
                responses.update(ERROR_RESPONSES)

        app.openapi_schema = schema
        return schema

    app.openapi = openapi_schema

from __future__ import annotations

from typing import Any

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc: Exception, context: dict[str, Any]) -> Response:
    response = exception_handler(exc, context)
    if response is None:
        return Response(
            {
                "error": {
                    "code": "server_error",
                    "detail": "An unexpected error occurred.",
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    detail = response.data
    if isinstance(detail, dict) and "detail" in detail:
        payload = {
            "error": {
                "code": getattr(exc, "default_code", "error"),
                "detail": detail["detail"],
            }
        }
    else:
        payload = {
            "error": {
                "code": getattr(exc, "default_code", "validation_error"),
                "detail": detail,
            }
        }

    response.data = payload
    return response


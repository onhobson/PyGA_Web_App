from app.core.exceptions import InvalidAddressErrorGroup, InvalidAddressError, ServiceError

from fastapi import Request
from fastapi.responses import JSONResponse


async def invalid_address_handler(
    request: Request,
    exc:     InvalidAddressError
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": [_format_invalid_address_response(exc)]
        }
    )


async def invalid_address_group_handler(
    request: Request,
    exc:     InvalidAddressErrorGroup
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": [
                _format_invalid_address_response(e) for e in exc.exceptions # type: ignore
            ]
        }
    )


async def service_error_handler(
    request: Request,
    exc:     ServiceError
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "msg": str(exc),
            "service": exc.service
        }
    )



def _format_invalid_address_response(exc: InvalidAddressError):
    return {
        "type": "invalid_address_error",
        "msg": str(exc),
        "input": {
            "name": exc.name,
            "address": exc.address
        }
    }

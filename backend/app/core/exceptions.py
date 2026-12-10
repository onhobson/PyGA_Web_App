
from typing import Sequence
from fastapi import status

class AppError(Exception):
    status_code: int = status.HTTP_400_BAD_REQUEST

    def __init__(
        self, message: str, status_code: int | None = None
    ) -> None:
        if status_code is not None:
            self.status_code = status_code

        super().__init__(message)


class ServiceError(AppError):
    service: str

    def __init__(
        self, message: str, service: str, status_code: int | None = None
    ) -> None:
        self.service = service
        super().__init__(message, status_code)
        


class InvalidAddressError(AppError):
    address: str
    
    def __init__(
        self, name: str, address: str
    ) -> None:
        self.name = name
        self.address = address
        super().__init__(
            "The given address could not be parsed correctly",
            status.HTTP_422_UNPROCESSABLE_CONTENT
        )


class InvalidAddressErrorGroup(ExceptionGroup):
    status_code = status.HTTP_422_UNPROCESSABLE_CONTENT

    def __init__(
        self, message: str, exceptions: Sequence[InvalidAddressError]
    ) -> None:
        super().__init__(message, exceptions)


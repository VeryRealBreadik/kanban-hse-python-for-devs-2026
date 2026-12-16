from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import (
    AccountNotFoundError,
    DuplicateAccountUsernameError,
    InsufficientPermissionsError,
    InvalidAccountPasswordError,
    InvalidRefreshTokenError,
)


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(
        DuplicateAccountUsernameError,
        duplicate_account_username_error_handler,
    )
    app.add_exception_handler(
        AccountNotFoundError,
        account_not_found_error_handler,
    )
    app.add_exception_handler(
        InsufficientPermissionsError,
        insufficient_permissions_error_handler,
    )
    app.add_exception_handler(
        InvalidAccountPasswordError,
        invalid_account_password_error_handler,
    )
    app.add_exception_handler(
        InvalidRefreshTokenError,
        invalid_refresh_token_error_handler,
    )


async def duplicate_account_username_error_handler(
    request: Request, exc: DuplicateAccountUsernameError
):
    return JSONResponse(
        status_code=409,
        content={"message": exc.err_message},
    )


async def account_not_found_error_handler(request: Request, exc: AccountNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"message": exc.err_message},
    )


async def insufficient_permissions_error_handler(
    request: Request, exc: InsufficientPermissionsError
):
    return JSONResponse(
        status_code=403,
        content={"message": exc.err_message},
    )


async def invalid_account_password_error_handler(
    request: Request, exc: InvalidAccountPasswordError
):
    return JSONResponse(
        status_code=401,
        content={"message": exc.err_message},
    )


async def invalid_refresh_token_error_handler(
    request: Request, exc: InvalidRefreshTokenError
):
    return JSONResponse(
        status_code=401,
        content={"message": exc.err_message},
    )

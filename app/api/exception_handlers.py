from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions import (
    AccountNotAssignedToTaskError,
    AccountNotFoundError,
    DuplicateAccountUsernameError,
    InsufficientPermissionsError,
    InvalidAccountPasswordError,
    InvalidRefreshTokenError,
    TaskNotFoundError,
)


def register_exception_handlers(
    app: FastAPI,
) -> None:  # Функция для регистрации всех exception_handlers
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
    app.add_exception_handler(
        TaskNotFoundError,
        task_not_found_error_handler,
    )
    app.add_exception_handler(
        AccountNotAssignedToTaskError,
        account_not_assigned_to_task_error_handler,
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


async def task_not_found_error_handler(request: Request, exc: TaskNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"message": exc.err_message},
    )


async def account_not_assigned_to_task_error_handler(
    request: Request, exc: AccountNotAssignedToTaskError
):
    return JSONResponse(
        status_code=404,
        content={"message": exc.err_message},
    )

class BaseAppException(Exception):
    def __init__(self, err_message: str):
        super().__init__(err_message)
        self.err_message = err_message


class DuplicateAccountUsernameError(BaseAppException): ...


class AccountNotFoundError(BaseAppException): ...


class InsufficientPermissionsError(BaseAppException): ...


class InvalidAccountPasswordError(BaseAppException): ...


class InvalidRefreshTokenError(BaseAppException): ...


class TaskNotFoundError(BaseAppException): ...


class AccountNotAssignedToTaskError(BaseAppException): ...

class BaseAppException(Exception):  # Базовый класс ошибки бизнес-логики
    def __init__(self, err_message: str):
        super().__init__(err_message)
        self.err_message = err_message  # Новый аттрибут класса для удобного
        # использования в exception handlers fastapi


class DuplicateAccountUsernameError(BaseAppException): ...


class AccountNotFoundError(BaseAppException): ...


class InsufficientPermissionsError(BaseAppException): ...


class InvalidAccountPasswordError(BaseAppException): ...


class InvalidRefreshTokenError(BaseAppException): ...


class TaskNotFoundError(BaseAppException): ...


class AccountNotAssignedToTaskError(BaseAppException): ...

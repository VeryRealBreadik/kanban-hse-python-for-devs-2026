from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Account
from app.dtos.account import AccountCreateDTO, AccountUpdatePasswordDTO


class AccountsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all_accounts(self) -> list[Account]: ...

    async def get_account_by_id(self, id: int) -> Account | None: ...

    async def get_account_by_username(self, username: str) -> Account | None: ...

    def create_account(self, new_account: AccountCreateDTO) -> Account: ...

    def update_account_password(
        self, account: Account, updates: AccountUpdatePasswordDTO
    ) -> Account: ...

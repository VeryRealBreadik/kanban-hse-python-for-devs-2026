from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Account
from app.dtos.account import AccountCreateDTO, AccountUpdatePasswordDTO


class AccountsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all_accounts(self) -> list[Account]:
        stmt = select(Account)
        return (await self.session.execute(stmt)).scalars().all()

    async def get_account_by_id(self, id: int) -> Account | None:
        return await self.session.get(Account, id)

    async def get_accounts_by_ids(self, ids: list[int]) -> list[Account]:
        stmt = select(Account).where(Account.id.in_(ids))
        return (await self.session.execute(stmt)).scalars().all()

    async def get_account_by_username(self, username: str) -> Account | None:
        stmt = select(Account).where(Account.username == username)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    def create_account(self, new_account: AccountCreateDTO) -> Account:
        new_db_account = Account(
            name=new_account.name,
            surname=new_account.surname,
            username=new_account.username,
            password_hash=new_account.password_hash,
        )
        self.session.add(new_db_account)
        return new_db_account

    def update_account_password(
        self, account: Account, updates: AccountUpdatePasswordDTO
    ) -> Account:
        account.password_hash = updates.password_hash
        self.session.add(account)
        return account

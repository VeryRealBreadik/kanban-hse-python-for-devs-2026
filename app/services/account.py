from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.account import AccountsRepository


class AccountsService:
    def __init__(self, session: AsyncSession, accounts_repo: AccountsRepository):
        self.session = session
        self.accounts_repo = accounts_repo

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Account
from app.db.repositories.account import AccountsRepository
from app.dtos.account import AccountCreateDTO, AccountUpdatePasswordDTO


class TestAccountsRepository:
    async def test_repo_gets_all_accounts(self, db_session: AsyncSession):
        repo = AccountsRepository(session=db_session)

        new_account1 = Account(
            name="test-name1",
            surname="test_surname1",
            username="test-username1",
            password_hash="some-password-hash1",
        )
        new_account2 = Account(
            name="test-name2",
            surname="test_surname2",
            username="test-username2",
            password_hash="some-password-hash2",
        )
        db_session.add_all([new_account1, new_account2])
        await db_session.flush()

        db_accounts = await repo.get_all_accounts()

        assert len(db_accounts) == 2
        assert {new_account1.username, new_account2.username} == {
            db_account.username for db_account in db_accounts
        }

    async def test_repo_gets_existing_account_by_id(self, db_session: AsyncSession):
        repo = AccountsRepository(session=db_session)

        new_account1 = Account(
            name="test-name1",
            surname="test_surname1",
            username="test-username1",
            password_hash="some-password-hash1",
        )
        new_account2 = Account(
            name="test-name2",
            surname="test_surname2",
            username="test-username2",
            password_hash="some-password-hash2",
        )
        db_session.add_all([new_account1, new_account2])
        await db_session.flush()
        await db_session.refresh(new_account1, ["id"])
        new_account1_id = new_account1.id

        db_account = await repo.get_account_by_id(new_account1_id)

        assert db_account is not None
        assert new_account1.username == db_account.username

    async def test_repo_cannot_get_nonexistent_account_by_id(
        self, db_session: AsyncSession
    ):
        repo = AccountsRepository(session=db_session)

        new_account1 = Account(
            name="test-name1",
            surname="test_surname1",
            username="test-username1",
            password_hash="some-password-hash1",
        )
        new_account2 = Account(
            name="test-name2",
            surname="test_surname2",
            username="test-username2",
            password_hash="some-password-hash2",
        )
        db_session.add_all([new_account1, new_account2])
        await db_session.flush()
        await db_session.refresh(new_account1, ["id"])
        new_account1_id = new_account1.id

        db_account = await repo.get_account_by_id(new_account1_id + 999)

        assert db_account is None

    async def test_repo_gets_existing_account_by_username(
        self, db_session: AsyncSession
    ):
        repo = AccountsRepository(session=db_session)

        new_account1 = Account(
            name="test-name1",
            surname="test_surname1",
            username="test-username1",
            password_hash="some-password-hash1",
        )
        new_account2 = Account(
            name="test-name2",
            surname="test_surname2",
            username="test-username2",
            password_hash="some-password-hash2",
        )
        db_session.add_all([new_account1, new_account2])

        db_account = await repo.get_account_by_username("test-username1")

        assert db_account is not None
        assert new_account1.username == db_account.username

    async def test_repo_cannot_get_nonexistent_account_by_username(
        self, db_session: AsyncSession
    ):
        repo = AccountsRepository(session=db_session)

        new_account1 = Account(
            name="test-name1",
            surname="test_surname1",
            username="test-username1",
            password_hash="some-password-hash1",
        )
        new_account2 = Account(
            name="test-name2",
            surname="test_surname2",
            username="test-username2",
            password_hash="some-password-hash2",
        )
        db_session.add_all([new_account1, new_account2])

        db_account = await repo.get_account_by_username("test-username9999")

        assert db_account is None

    async def test_repo_creates_account(self, db_session: AsyncSession):
        repo = AccountsRepository(session=db_session)

        new_account_dto = AccountCreateDTO(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        new_account = repo.create_account(new_account_dto)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        db_account = await db_session.get(Account, new_account.id)

        assert db_account is not None
        assert new_account.username == db_account.username

    async def test_repo_updates_account_password(self, db_session: AsyncSession):
        repo = AccountsRepository(session=db_session)

        new_account = Account(
            name="test-name",
            surname="test_surname",
            username="test-username",
            password_hash="some-password-hash",
        )
        db_session.add(new_account)
        await db_session.flush()
        await db_session.refresh(new_account, ["id"])

        account_password_update_dto = AccountUpdatePasswordDTO(
            password_hash="new-some-password-hash",
        )

        repo.update_account_password(new_account, account_password_update_dto)
        await db_session.flush()

        db_account = await db_session.get(Account, new_account.id)

        assert db_account is not None
        assert new_account.username == db_account.username
        assert new_account.password_hash == account_password_update_dto.password_hash

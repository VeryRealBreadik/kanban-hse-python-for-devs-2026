from fastapi import FastAPI, APIRouter

from app.api.routers.account import router as account_router
from app.api.routers.auth import router as auth_router
from app.api.routers.task import router as task_router
from app.api.exception_handlers import register_exception_handlers


main_router = APIRouter(prefix="/api/v1")  # Главный роутер с базовой частью url

main_router.include_router(account_router)
main_router.include_router(auth_router)
main_router.include_router(task_router)

app = FastAPI()
app.include_router(main_router)
register_exception_handlers(app)

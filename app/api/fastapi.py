from fastapi import FastAPI, APIRouter


app = FastAPI()
main_router = APIRouter(prefix="/api/v1")
app.include_router(main_router)

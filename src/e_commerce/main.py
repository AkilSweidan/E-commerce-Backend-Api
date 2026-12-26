from fastapi import FastAPI
from e_commerce.routers.user import router
app = FastAPI()
app.include_router(router)
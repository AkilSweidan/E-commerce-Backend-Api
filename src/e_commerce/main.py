from fastapi import FastAPI
from e_commerce.routers.user import router
app = FastAPI(title= "E-Commerce")
app.include_router(router)
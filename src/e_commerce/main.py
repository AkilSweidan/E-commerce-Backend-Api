from fastapi import FastAPI
from e_commerce.routers.user import router
from e_commerce.routers.product import router_products
from e_commerce.routers.category import router_category
app = FastAPI(title= "E-Commerce")
app.include_router(router)
app.include_router(router_products)
app.include_router(router_category)
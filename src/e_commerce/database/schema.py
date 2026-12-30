
from sqlmodel import SQLModel , Field
from decimal import Decimal
from .connection import engine
from datetime import datetime , timezone


def create_tables():
    SQLModel.metadata.create_all(engine)


class Users(SQLModel , table =True) : 
    id: int | None = Field(default=None, primary_key=True)
    username : str = Field(unique= True , nullable= False)
    email : str = Field(unique= True , nullable= False )
    password_hash  :str = Field(nullable= False)
    role : str = Field( nullable= False , default= "User" )


class Categories(SQLModel , table= True) : 
    id: int | None = Field(default=None, primary_key=True)
    name : str = Field(nullable= False)
    description : str = Field(default= None)
    seller_id: int | None = Field(foreign_key="users.id" , default= None)


class Products(SQLModel , table = True ) : 
    id: int | None = Field(default=None, primary_key=True)
    name : str = Field(nullable= False)
    price : Decimal = Field(nullable= False) 
    stock: int = Field(default=0, ge=0)
    category_id : int = Field(foreign_key= "categories.id" , nullable= False)
    seller_id: int = Field(foreign_key="users.id",nullable=False)


class Carts(SQLModel , table = True) : 
    id: int | None = Field(default=None, primary_key=True)
    user_id : int = Field(foreign_key= "users.id" , nullable= False)
    created_at : datetime = Field(nullable= False ,  default_factory=lambda: datetime.now(timezone.utc))


class CartItems(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    cart_id: int = Field(foreign_key="carts.id")
    product_id: int = Field(foreign_key="products.id")
    quantity: int = Field(default=1, ge=1)


create_tables()
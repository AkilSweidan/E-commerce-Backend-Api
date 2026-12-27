from fastapi import APIRouter , Depends , Path ,HTTPException , status  , Body , Query
from e_commerce.database.connection import get_session
from sqlmodel import Session , select , update , delete
from pydantic import BaseModel , NameEmail  , Field 
from typing import Annotated
from decimal import Decimal
from sqlmodel import Session , select , update , insert
from e_commerce.database.schema import Products , Users
from e_commerce.routers.user import get_current_user , CurrentUser


router_products = APIRouter(prefix="/product" , tags=["Products"])

class Product(BaseModel):
    name : str 
    price : Decimal = Field (gt= 0 )
    stock: int = Field(default=0, gt=0)
    category_id : int

def check_user(user : Annotated[ CurrentUser , Depends(get_current_user)] , db : Annotated[Session , Depends(get_session)]) : 
    statment = select(Users).where(Users.email == user.email )
    Seller = db.exec(statement=statment).first()
    Allowed = ["Seller" , "Admin"]
    if Seller is None or Seller.role not in Allowed: 
        raise HTTPException(status_code= status.HTTP_403_FORBIDDEN , detail= "Only For Sellers")
    else : return Seller


@router_products.post("/CreateProduct" ,status_code= status.HTTP_201_CREATED)
def Create_Product(p : Product , 
                   creator : Annotated[CurrentUser , Depends(get_current_user)] , 
                   db : Annotated[Session , Depends(get_session)]) : 
    creator = check_user(creator , db=db)
    product = Products(id= None , name=p.name , price= p.price , stock= p.stock , category_id= p.category_id , seller_id= creator.id)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product

@router_products.get("/get/{id}")
def get_user_products(id : Annotated[int , Path(ge=0)] ,
                    db : Annotated[Session , Depends(get_session)] ,
                    q : Annotated[str | None , Query()] = None ) : 
    if q == "product" : statment = select(Products).where(Products.id == id)
    else : statment = select(Products).where(Products.seller_id == id)
    products = db.exec(statement=statment).all()
    if not products : raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail= "No products for this Seller")
    return products

@router_products.patch("/update{product_id}")
def update_product(product_id :Annotated[int , Path(ge=0)] ,
                    creator : Annotated[CurrentUser , Depends(check_user)],
                    db : Annotated[Session , Depends(get_session)] ,
                    updated_product : Annotated[Product , Body()]):
    statement = select(Products).where(Products.id == product_id and creator.id == Products.seller_id)
    product = db.exec(statement=statement).first()
    if product : 
        statement_update = update(Products).where(Products.id == product_id and creator.id == Products.seller_id).values(updated_product.model_dump())
        db.exec(statement=statement_update)
        db.commit()
        return updated_product
    else : raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail= "Product Not Found")

@router_products.delete("/delete/{product_id}" , status_code= status.HTTP_204_NO_CONTENT)
def delete_product(product_id : Annotated[int , Path ] , 
                   creator : Annotated[CurrentUser , Depends(get_current_user)],
                   db : Annotated[Session , Depends(get_session)]) : 
    statement = select(Products).where(Products.id == product_id and Products.seller_id == creator.id)
    product = db.exec(statement= statement)
    if product is None : raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail="Product Not Found")
    statmen_delete = delete(Products).where(Products.id == product_id and Products.seller_id == creator.id)
    db.exec(statement=statmen_delete)
    db.commit()
    return "Deleted"
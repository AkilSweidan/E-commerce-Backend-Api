from fastapi import APIRouter , Depends , Path ,HTTPException , status  , Body , Query
from e_commerce.database.connection import get_session
from sqlmodel import Session , select , update , delete
from pydantic import BaseModel , NameEmail  , Field 
from typing import Annotated
from e_commerce.database.schema import Products , Users , Carts ,CartItems
from e_commerce.routers.product import check_user
from e_commerce.routers.user import get_current_user , CurrentUser
from datetime import datetime , timezone
router_cart = APIRouter(prefix="/cart" , tags=["Cart"])


@router_cart.post("/AddCart") 
def Add_Cart(product : Annotated[Products , Body()] , 
             creator : Annotated[CurrentUser , Depends(check_user)] , 
             db : Annotated[Session , Depends(get_session)],
             quantity : Annotated[int | None, Query(gt = 0)] = None) : 
    s = select(Products).where(Products.id == product.id)
    check_product = db.exec(s).first()
    if not check_product or  check_product.stock < 1: raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail= "Product Not available")
    Cart_create = Carts(user_id= creator.id )
    db.add(Cart_create) 
    db.commit()
    added = CartItems(cart_id= Cart_create.id , product_id= product.id , quantity=quantity)
    db.add(added)
    db.commit()
    return added.model_dump()

@router_cart.get("/cartItems/{cart_id}")
def get_cart_items(cart_id : Annotated[int , Path()] , 
                   creator : Annotated[CurrentUser , Depends(check_user)] , 
                   db: Annotated[Session , Depends(get_session)]) : 
    s = select(Carts).where(Carts.id == cart_id and creator.id == Carts.user_id)
    check_cart = db.exec(s).first()
    ss = select(CartItems).where(CartItems.cart_id == cart_id)
    get_item = db.exec(ss).all()
    if  check_cart is None or get_item is None: raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail= "Not available for this user")
    return get_item

@router_cart.patch("/update/cartItems")
def update_cartItems(curentitems : Annotated[CartItems , Body()] , 
                     creator : Annotated[CurrentUser , Depends(check_user)] , 
                     db : Annotated[Session , Depends(get_session)]) : 
    #check part 
    s_cart_id = select(Carts).where(Carts.id == curentitems.cart_id)
    e = db.exec(s_cart_id).first()
    if e is None : raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Invalid Cart Id")
    if e.user_id != creator.id : raise HTTPException(status_code= status.HTTP_401_UNAUTHORIZED)
    update_s = update(CartItems).where(curentitems.id == CartItems.id).values(curentitems.model_dump())
    db.exec(update_s)
    db.commit()
    return curentitems

@router_cart.delete("/cart/delete/{cart_id}")
def cart_delete(cart_id : Annotated[int , Path(ge=0)] ,
                creator : Annotated[CurrentUser , Depends(check_user)] , 
                db : Annotated[Session , Depends(get_session)]) :
    s_cart_id = select(Carts).where(Carts.id == cart_id)
    e = db.exec(s_cart_id).first()
    if e is None : raise HTTPException(status_code=status.HTTP_404_NOT_FOUND , detail="Invalid Cart Id")
    if e.user_id != creator.id : raise HTTPException(status_code= status.HTTP_401_UNAUTHORIZED)
    s = delete(Carts).where(Carts.id == cart_id)
    s1 = delete(CartItems).where(CartItems.cart_id == cart_id)
    db.exec(s1)
    db.commit()
    db.exec(s)
    db.commit()
    return "Deleted"
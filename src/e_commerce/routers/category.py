from fastapi import APIRouter , Depends , Path ,HTTPException , status  , Body , Query
from e_commerce.database.connection import get_session
from sqlmodel import Session , select , update , delete 
from pydantic import BaseModel , NameEmail  , Field 
from typing import Annotated
from e_commerce.database.schema import Products , Users , Categories
from e_commerce.routers.user import get_current_user , CurrentUser
from e_commerce.routers.product import check_user

router_category = APIRouter(prefix="/categry" , tags=["Category"])

class catogry(BaseModel) :
    name : str = Field(nullable= False)
    description : str = Field(default= None)
   
@router_category.post("/create" , status_code= status.HTTP_201_CREATED)
def Create_catogry(c :Annotated[catogry , Body()] , 
                   creator : Annotated[CurrentUser , Depends(check_user)],
                   db : Annotated[Session , Depends(get_session)])  :
    
    catogry_added = Categories(id= None , name= c.name , description= c.description , seller_id= creator.id )
    db.add(catogry_added)
    db.commit()
    db.refresh(catogry_added)
    return catogry_added


@router_category.get("/GetProducts/{Category}")
def get_products_category(Category : Annotated[str , Path()] ,
                          db : Annotated[Session , Depends(get_session)]) : 
    statement = select(Categories).where(Categories.name == Category)
    categories = db.exec(statement).all()
    products = []
    if categories :
        for cat in categories : 
            statement_p = select(Products).where(cat.id == Products.category_id)
            product = db.exec(statement_p).all()
            for p in product : products.append(p)
        return products
    raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail= "No Products for this Category")



@router_category.get("/get/{seller_id}")
def get_category(seller_id :Annotated[int , Path(ge=0)] , 
                 db : Annotated[Session , Depends(get_session)]) : 
    statment = select(Categories).where(Categories.seller_id == seller_id)
    c = db.exec(statement= statment).all()
    if not c : raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail= "No Categories Found For This SELLER")
    return c


@router_category.patch("/Update")
def update_Category(updated : Annotated[Categories , Body()] , 
                    creator : Annotated[CurrentUser , Depends(check_user)],
                    db : Annotated[Session , Depends(get_session)]) :
    statement_get_c = select(Categories).where(Categories.seller_id == creator.id and updated.id == Categories.id)
    current_c = db.exec(statement= statement_get_c).first()
    if current_c : 
        statment = update(Categories).where(Categories.seller_id == creator.id and updated.id == Categories.id).values(updated.model_dump())
        db.exec(statement=statment)
        db.commit()
        return updated.model_dump()
    else : raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail= "No Categories Found For This SELLER")

@router_category.delete("/delete/{category_id}" , status_code=status.HTTP_204_NO_CONTENT)
def delete_categor(category_id : Annotated[int , Path(ge=0)] , 
                   creator : Annotated[CurrentUser , Depends(check_user)],
                    db : Annotated[Session , Depends(get_session)]) :
    statement_get_c = select(Categories).where(Categories.seller_id == creator.id)
    catogrys = db.exec(statement= statement_get_c).all()
    for c in catogrys : 
        if c.id == category_id :
            statment = select(Products).where(c.id == Products.category_id)
            products = db.exec(statement=statment).all()
            if len(products) == 0 :
                statement = delete(Categories).where(Categories.id == category_id)
                db.exec(statement=statement)
                db.commit()
                return "Deleted"
            else : raise HTTPException(status_code= status.HTTP_409_CONFLICT , detail="Cannot delete category because it contains products")
    raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail="Product Not Found") 


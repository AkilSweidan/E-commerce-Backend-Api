from fastapi import APIRouter , Body , Query , Header , Depends ,Path ,HTTPException , status
from e_commerce.database.connection import get_session
from sqlmodel import Session , select
from pydantic import BaseModel , NameEmail  , Field 
from typing import Annotated
from e_commerce.database.schema import Users
from  pwdlib import PasswordHash

password_hash=PasswordHash.recommended()

router = APIRouter(prefix="/user")

class User(BaseModel) : 
    username : str = Field(min_length= 4)
    email : NameEmail 
    password : str = Field(min_length= 8)

class UserProfile(BaseModel) : 
    username : str 
    role : str 

class UserDataBase(User):
    id : int | None = None
    role : str = Field(default="Buyer")

@router.post("/create"  , status_code= status.HTTP_201_CREATED  , response_model= User)
def Create_User(u : Annotated[User,  Body()]  , db : Annotated[Session , Depends(get_session)] ) : 
    hashed_password = password_hash.hash(u.password)
    u.password = hashed_password
    statement_check_username = select(Users).where(Users.username == u.username)
    username_checker = db.exec(statement= statement_check_username).first()
    statement_check_email = select(Users).where(Users.email == u.email.email)
    email_checker  = db.exec(statement= statement_check_email).first()
    if email_checker != None or username_checker != None : raise HTTPException(status_code= status.HTTP_405_METHOD_NOT_ALLOWED , detail= "Username OR Email Taken")
    user = UserDataBase(**u.model_dump())
    user.email = str(user.email.email)
    user_database = Users(email= user.email , id = user.id , username= user.username , password_hash=hashed_password ,role = user.role )
    db.add(user_database)
    db.commit()
    return u

@router.get("/{uname}" ,response_model= UserProfile)
def get_profile(uname : Annotated[str , Path()]  ,db : Annotated[Session , Depends(get_session)]) : 
    statement = select(Users).where(Users.username == uname)
    userprofileDatabase = db.exec(statement=statement).first() 
    if not userprofileDatabase : raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail= "This user in not available")
    return userprofileDatabase

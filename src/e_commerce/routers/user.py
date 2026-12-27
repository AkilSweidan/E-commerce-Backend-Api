from fastapi import APIRouter , Body , Query , Header , Depends ,Path ,HTTPException , status 
from fastapi.security import OAuth2PasswordBearer , OAuth2PasswordRequestForm
from e_commerce.database.connection import get_session
from sqlmodel import Session , select , update
from pydantic import BaseModel , NameEmail  , Field 
from typing import Annotated
from e_commerce.database.schema import Users
from  pwdlib import PasswordHash
import jwt
from jwt.exceptions import InvalidTokenError
from dotenv import load_dotenv
import os
from datetime import timedelta , UTC 
import datetime
password_hash=PasswordHash.recommended()
router = APIRouter(prefix="/user" , tags= ["User"])

class User(BaseModel) : 
    username : str = Field(min_length= 4)
    email : NameEmail 
    password : str = Field(min_length= 8)

class CurrentUser(BaseModel) : 
    username : str = Field(min_length= 4)
    email : str 
    role : str

class UserProfile(BaseModel) : 
    username : str 
    role : str 

class UserDataBase(User):
    id : int | None = None
    role : str = Field(default="Buyer")

class Token(BaseModel) : 
    access_token :str 
    token_type : str 



Secret_key = os.getenv("Secret_Key")
algo = "HS256"
expire = 30 
DUMMY_HASH = password_hash.hash("random pass")
token_getter = OAuth2PasswordBearer(tokenUrl="/user/login")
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

@router.post("/login")
def login(us : Annotated[OAuth2PasswordRequestForm , Depends()], db : Annotated[Session , Depends(get_session)] ) :
    statement_email = select(Users).where(us.username == Users.email)
    check_email = db.exec(statement_email).first()
    if check_email is None: 
        password_hash.verify(us.password, DUMMY_HASH)
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail= "Incorrect Email Or Password")
    
    check_pass = password_hash.verify(us.password, check_email.password_hash)
    print(check_pass)
    if  check_pass is None  : 
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail= "Incorrect Email Or Password")

    data = {"user": check_email.email}
    t = Token(access_token= create_token(data= data , expires_delta= None) , token_type= "Bearer")
    return  t
     

def get_current_user(t : Annotated[str , Depends(token_getter)] , db : Annotated[Session , Depends(get_session)]) :
    try : 
        decoded = jwt.decode(jwt= t , algorithms= [algo] , key= Secret_key  )
        email = decoded.get("user")
        if not email : raise HTTPException(status_code= status.HTTP_401_UNAUTHORIZED , detail= "Invalid Token")
        statement_user = select(Users).where(Users.email ==email)
        Curent_User = db.exec(statement= statement_user).first()
        data_returned = CurrentUser(username= Curent_User.username , email= email , role= Curent_User.role)
        return data_returned
    except InvalidTokenError : 
        raise HTTPException(status_code= status.HTTP_401_UNAUTHORIZED , detail= "Invalid Token")
@router.get("/me")
def get_me(user : Annotated[CurrentUser , Depends(get_current_user)]) -> CurrentUser : 
    return user


@router.get("/{uname}" ,response_model= UserProfile)
def get_profile(uname : Annotated[str , Path()]  ,db : Annotated[Session , Depends(get_session)]) : 
    statement = select(Users).where(Users.username == uname)
    userprofileDatabase = db.exec(statement=statement).first() 
    if not userprofileDatabase : raise HTTPException(status_code= status.HTTP_404_NOT_FOUND , detail= "This user in not available")
    return userprofileDatabase


@router.patch("/ChangePassword")
def change(new_pass : Annotated[str , Body()] , cUser : Annotated[CurrentUser , Depends(get_current_user)] , db : Annotated[Session , Depends(get_session)]) : 
    new_pass = password_hash.hash(new_pass)
    statment = update(Users).where(Users.username == cUser.username).values(password_hash = new_pass)
    db.exec(statement= statment)
    db.commit()
    raise HTTPException(status_code= status.HTTP_202_ACCEPTED , detail= "Password Changed ")
def create_token(data : dict , expires_delta : timedelta | None) : 
    data_to_encode = data.copy()
    if expires_delta is None:
        expires_delta = timedelta(minutes=15)
    expire = datetime.datetime.now(UTC) + expires_delta
    data_to_encode.update({"exp": expire})
    return jwt.encode(
        payload=data_to_encode,
        algorithm=algo,
        key=Secret_key
    )

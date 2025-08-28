from fastapi import Depends,  APIRouter, HTTPException, status
from pydantic import BaseModel
from models import Users
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from database import SessionLocal
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt, JWTError
from datetime import timedelta, datetime

router = APIRouter(
    prefix='/auth',
    tags=['auth']
)

SECRET_KEY = '123456789as'
ALGORITHM = 'HS256'


def get_db():
    
    # Yield significa que solo se ejecuta el codigo anterior e incluyendo la sentencia yield antes de enviar una respuesta
    db = SessionLocal()
    try:
        yield db
    
    # El codigo que le sigue del a sentencia yield significa que una vez entregada la respuesta finalizara la coneccion a la base de datos
    finally:
        db.close()
        
bcrypt_context = CryptContext(
    schemes=['bcrypt'],
    deprecated='auto'
)

oauth2_bearer = OAuth2PasswordBearer(tokenUrl='auth/token')

db_dependency = Annotated[Session, Depends(get_db)]

def authenticate_user(username:str, password:str, db):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    return user


def create_access_token(username:str, user_id:int, role:str,expires_delta:timedelta):
    encode = {
        'sub':username,
        'id':user_id,
        'role':role
    }
    expires = datetime.now() + expires_delta
    encode.update({
        'exp':expires
    })
    
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM) 


async def get_current_user(token:Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username:str = payload.get('sub')
        user_id:int = payload.get('id')
        user_role:str = payload.get('role')
        
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Could not validate user.')

        return {'username':username, 'id':user_id, 'role':user_role}
    
    except JWTError as e:
        print(e)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Could not validate user.')
        
    
class CreateUserRequest(BaseModel):
    username:str
    email:str
    first_name:str
    last_name:str
    hashed_password:str
    role:str
    
    # Recuerda siempre que si se quiere usar una funcion y personalizara se puede usar el 
    # super esto añade funcionalidad al origen de la misma y personalizas
    def model_dump(self):
        data = super().model_dump()
        data['hashed_password'] = bcrypt_context.hash(data['hashed_password'])
        return data

class Token(BaseModel):
    access_token:str
    token_type:str

@router.post('/')
async def create_user(create_user_request:CreateUserRequest, db: db_dependency):
    
    try:
        create_user_model = Users(**create_user_request.model_dump())
        print(create_user_model.__dict__)
        db.add(create_user_model)
        db.commit()
        db.close()
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail='Todo not found')


@router.get('/all_user')
async def all_user(db:db_dependency):
    return db.query(Users).all() 

@router.post('/token', response_model=Token)
async def login_for_access_token(form_data:Annotated[OAuth2PasswordRequestForm, Depends()], db:db_dependency):
    
    user = authenticate_user(form_data.username,form_data.password, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Could not validate user.')
    
    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=20))
    return {'access_token':token, 'token_type':'bearer'}

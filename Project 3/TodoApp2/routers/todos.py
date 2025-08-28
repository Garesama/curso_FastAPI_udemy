from fastapi import Depends, HTTPException, status, Path, APIRouter
from pydantic import BaseModel, Field
from models import Todo
from typing import Annotated
from sqlalchemy.orm import Session
from database import SessionLocal
from .auth import get_current_user

router = APIRouter()

def get_db():
    
    # Yield significa que solo se ejecuta el codigo anterior e incluyendo la sentencia yield antes de enviar una respuesta
    db = SessionLocal()
    try:
        yield db
    
    # El codigo que le sigue del a sentencia yield significa que una vez entregada la respuesta finalizara la coneccion a la base de datos
    finally:
        db.close()
        
db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


class TodoRequest(BaseModel):
    title:str = Field(min_length=3)
    description:str = Field(min_length=3, max_length=100)
    priority:int = Field(gt=0, lt=6)
    complete:bool

        
@router.get("/")
# Depends (inyeccion de dependencia) lo que significa es que para que se pueda dar la ejecuccion del api primero debe cumplirse ciertas condiciones, dependencias
# Ejemplo en esta linea de codigo el endpoint para que funcione depende de que se genere la conexion a la base de datos
async def read_all(user:user_dependency, db:db_dependency):
    if user is None:
        raise HTTPException(status_code= status.HTTP_401_UNAUTHORIZED, detail='Authentication Failed')
    
    return db.query(Todo).filter(Todo.owner_id == user.get('id')).all()

@router.get("/todo/{todo_id}", status_code=status.HTTP_200_OK)
async def read_todo(user:user_dependency, db:db_dependency, todo_id:int = Path(gt=0)):
    
    if user is None:
        raise HTTPException(status_code= status.HTTP_401_UNAUTHORIZED, detail='Authentication Failed')
    
    todo_model = db.query(Todo).filter(Todo.id ==todo_id, Todo.owner_id == user.get('id')).first()
    if todo_model is not None:
        return todo_model
    raise HTTPException(status_code=404, detail='Todo not found')

@router.post("/todo", status_code=status.HTTP_201_CREATED)
async def create_todo(user:user_dependency, db: db_dependency, todo_request:TodoRequest):
    
    if user is None:
        raise HTTPException(status_code= status.HTTP_401_UNAUTHORIZED, detail='Authentication Failed')

    todo_model = Todo(**todo_request.model_dump(), owner_id = user.get('id'))

    db.add(todo_model)
    db.commit()
    db.close()


@router.put("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(user:user_dependency, db:db_dependency, todo_request:TodoRequest, todo_id:int = Path(gt=0)):

    if user is None:
        raise HTTPException(status_code= status.HTTP_401_UNAUTHORIZED, detail='Authentication Failed')

    todo_model = db.query(Todo).filter(Todo.id == todo_id, Todo.owner_id == user.get('id')).first()
    if todo_model is None:
        raise HTTPException(status_code=404, detail='Todo not found.')
    
    update = todo_request.model_dump(exclude=None)
    
    for key, value in update.items():
        setattr(todo_model, key, value)

    db.commit()
    db.close()
    
@router.delete("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(user:user_dependency, db:db_dependency, todo_request:TodoRequest, todo_id:int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code= status.HTTP_401_UNAUTHORIZED, detail='Authentication Failed')
    
    todo_model = db.query(Todo).filter(Todo.id == todo_id, Todo.owner_id == user.get('id')).first()
    
    if todo_model is None:
        raise HTTPException(status_code=404, detail='Todo not found.')
    
    db.query(Todo).filter(Todo.id == todo_id, Todo.owner_id == user.get('id')).delete()
    
    db.commit()
    db.close()




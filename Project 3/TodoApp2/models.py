from database import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
## para activar el modo columns en consola de sqlite3 se coloca .mode column
# se si quiere mejorar la visual agregando delimitadores es con .mode markdown
# tambien esta .mode box y .mode table


class Users(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True)
    username = Column(String, unique=True)
    first_name = Column(String)
    last_name = Column(String)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    role = Column(String)


class Todo(Base):
    __tablename__ = 'todos' # de este modo se declara que nombre va tener la tabla en bd
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    priority = Column(Integer)
    complete = Column(Boolean, default= False)
    owner_id = Column(Integer, ForeignKey("users.id"))
    
    
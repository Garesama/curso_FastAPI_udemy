from fastapi import FastAPI
import uvicorn
from routers import auth, todos, admin, users
import models
from database import engine

app = FastAPI()

models.Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(todos.router)
app.include_router(admin.router)
app.include_router(users.router)




if __name__ == '__main__':
    uvicorn.run('main:app', reload=True, port=8080, log_level='debug')
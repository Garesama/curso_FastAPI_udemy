from typing import Optional
from fastapi import FastAPI, Path, Query, HTTPException
from pydantic import BaseModel, Field
from starlette import status
import uvicorn

# PATH: En FastAPI, los parámetros de ruta (Path) y los parámetros de 
# consulta (Query) se utilizan para pasar información a una función de ruta, 
# pero de maneras diferentes. Los parámetros de ruta son parte de la URL, 
# mientras que los parámetros de consulta son opcionales y se agregan después 
# de un signo de interrogación en la URL
""" 
Parámetros de Ruta (Path):
Se utilizan para especificar partes variables de la URL que identifican un recurso específico. 
Se definen dentro de la ruta de la función (por ejemplo, /items/{item_id}). 
Son obligatorios y forman parte de la identificación del recurso. 
Se pueden validar y tipar para asegurar que reciban datos correctos. 
Ejemplo: "/items/{item_id}" donde item_id es un parámetro de ruta. 
Parámetros de Consulta (Query):
Se utilizan para pasar información adicional que modifica la solicitud, como filtros, ordenamiento, o paginación. 
Se agregan a la URL después del signo de interrogación (por ejemplo, /items?q=...&page=1). 
Son opcionales y pueden tener valores predeterminados. 
Se pueden validar y tipar como los parámetros de ruta. 
Ejemplo: "/items?q=search_term&page=1" donde q y page son parámetros de consulta.  """

app = FastAPI()

class Book:
    id:  int
    title: str
    author: str
    description: str
    reting: int
    published_date: int
    
    def __init__(self,id,title,author,description,reting, published_date):
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.reting = reting
        self.published_date = published_date

class BookRequest(BaseModel):
    id: Optional[int] = Field(description="ID is not needed on create", default=None)
    title: str = Field(min_length=3)
    author: str = Field(min_length=1)
    description: str = Field(min_length=1, max_length=100)
    reting: int = Field(gt=0, lt=6) ## gt = mayor que / lt menor que
    published_date: int = Field(gt=1999, lt=2031)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "title":"A new book",
                "author":"codingwithroby",
                "description":"A new description of a book",
                "rating":5,
                "published_date":2025
                
            }
        }
    }

BOOKS = [
    Book(1, 'Computer Science Pro', 'codingwithroby', 'A very nice book', 5, 2025),
    Book(2, 'Las venas abiertas de america latina', 'eduardo galeano', 'A great book!', 5,2025)
]
 

@app.get("/books", status_code=status.HTTP_200_OK)
async def real_all_books():
    return BOOKS

# ejemplo de path
@app.get("/books/{book_id}", status_code=status.HTTP_200_OK)
async def read_book(book_id:int = Path(gt=0)): #Con path se vuelve mas seguro el endpoint
    for book in BOOKS:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404,detail="Item not found")

        
@app.get("/books/", status_code=status.HTTP_200_OK)
async def read_book_by_rating(book_rating:int = Query(gt=0, lt=6)):
    books_to_return = []
    for book in BOOKS:
        if book.reting == book_rating:
            books_to_return.append(book)
    return books_to_return

@app.get("/book/published_date/", status_code=status.HTTP_200_OK)
async def read_book_published_date(book_published_date:int = Query(gt=1999, lt=2031)):
    books_published_date_return = []
    for book in BOOKS:
        if book.published_date == book_published_date:
            books_published_date_return.append(book)
    return books_published_date_return

# post v1 generico sin validaciones
# @app.post("/create_book")
# async def create_book(book_request=Body()):
#     BOOKS.append(book_request)

@app.post("create-book", status_code=status.HTTP_201_CREATED)
async def create_book(book_request:BookRequest):
    book = Book(**book_request.model_dump()) #Se usaba dict pero ya es un metodo que esta siendo obsolto
    BOOKS.append(find_book_id(book)) # funciona por el async y ademas que se le esta pasando el objeto definido
    
    
def find_book_id(book:Book):
    book.id = 1 if len(BOOKS) == 0 else BOOKS[-1].id+1
    return book


@app.put("/books/update_book",status_code=status.HTTP_204_NO_CONTENT)
async def update_book(book: BookRequest):
    book_changed = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book.id:
            BOOKS[i] = book
            book_changed = True
    if not book_changed:
        raise HTTPException(status_code=404, detail='Item not found')
            
@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id:int = Path(gt=0)):
    book_changed = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book_id:
            BOOKS.pop(i)
            book_changed = True
            break
    if not book_changed:
        raise HTTPException(status_code=404, detail='Item not found')
        


if __name__ == '__main__':
    uvicorn.run('books2_practica:app', reload=True, port=8080, log_level='debug')
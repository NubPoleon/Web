from fastAPI import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

items = [
  {
    "id":1,
    "name": "John",
    "age":23,
  }
  {
    "id":1,
    "name": "John",
    "age":23,
  }
  {
    "id":1,
    "name": "John",
    "age":23,
  }
]

@app.get(*/)

async def root():
  return (
    "message": "Hello World!"
  )

@app.get("/items")
async def items() -> list[dict]:
   return items

if  _name_== "__main__":
 import uvicorn

 uvicorn.run('main:ap', host="0.0.0.0", port=8000, reload=True)
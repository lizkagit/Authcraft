from fastapi import FastAPI
from app.db.session import engine, Base
from app.api import auth,users,elements

app = FastAPI(title="AuthCraft")


  
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(elements.router) #
@app.get("/")
def read_root():
    return {"status": "ok"}
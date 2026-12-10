import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.routers import auth, admin_content, dashboard, documents, favorites, search, wiki

app = FastAPI(title="ЭкоПорт")

templates = Jinja2Templates(directory="app/templates")

os.makedirs("app/static", exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/ping")
def ping():
    return {"status": "ok"}


app.include_router(dashboard.router)
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(wiki.router)
app.include_router(search.router)
app.include_router(favorites.router)
app.include_router(admin_content.router)

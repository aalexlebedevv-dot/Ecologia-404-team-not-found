import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers import admin_content, dashboard, documents, favorites, search, wiki

app = FastAPI(title="ЭкоПорт")

os.makedirs("app/static", exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
ы
app.include_router(dashboard.router)
app.include_router(documents.router)
app.include_router(wiki.router)
app.include_router(search.router)
app.include_router(favorites.router)
app.include_router(admin_content.router)

@app.get("/ping")
def ping():
    return {"status": "ok"}

import os

from fastapi import FastAPI, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.employee import Employee
from app.services import security
from app.routers import auth, admin_content, dashboard, documents, favorites, search, wiki

app = FastAPI(title="ЭкоПорт")

templates = Jinja2Templates(directory="app/templates")

os.makedirs("app/static", exist_ok=True)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/ping")
def ping():
    return {"status": "ok"}


@app.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("access_token")
    user = None
    if token:
        user_id = security.decode_access_token(token)
        if user_id:
            user = db.get(Employee, user_id)
    if not user:
        return RedirectResponse("/login", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={"user": user},
    )


app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(documents.router)
app.include_router(wiki.router)
app.include_router(search.router)
app.include_router(favorites.router)
app.include_router(admin_content.router)

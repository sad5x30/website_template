import os

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from httpx_oauth.clients.google import GoogleOAuth2

from schemas.users_schemas import UserCreate, UserRead

from services.auth import fastapi_users, auth_backend

app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# 1. Твои секреты Google (лучше загружать из .env файла)
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_OAUTH_STATE_SECRET = os.getenv("GOOGLE_OAUTH_STATE_SECRET")

google_client = GoogleOAuth2(
    GOOGLE_CLIENT_ID,
    GOOGLE_CLIENT_SECRET,
)

google_oauth_router = fastapi_users.get_oauth_router(
    oauth_client=google_client,
    backend=auth_backend,
    state_secret=GOOGLE_OAUTH_STATE_SECRET,
    associate_by_email=True,
    is_verified_by_default=True,  # Указываем, что пользователь подтвержден
)


# Роут для Логина / Логаута (Куки будут устанавливаться автоматически)
app.include_router(
    fastapi_users.get_auth_router(auth_backend),
    prefix="/auth",
    tags=["Auth"],
)

# Роут для Регистрации
app.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate),
    prefix="/auth",
    tags=["Auth"],
)

# 3. НОВЫЙ: Роутер для авторизации через Google
app.include_router(
    google_oauth_router,
    prefix="/auth/google",
    tags=["auth"],
)

@app.get("/", response_class=HTMLResponse)
async def home_page(request: Request):
    return templates.TemplateResponse(
        request=request,  # Можно передавать именованным аргументом
        name="index.html",
    )
import pytest 
import pytest_asyncio
from conftest import db_session
from models import Users

from httpx import ASGITransport, AsyncClient
from main import app, google_client

from fastapi_users.password import PasswordHelper

password_helper = PasswordHelper()

transport = ASGITransport(app=app)

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_async_session as async_session

from urllib.parse import urlparse, parse_qs

from unittest.mock import AsyncMock

@pytest_asyncio.fixture
async def user(db_session: AsyncSession):
        unique_id = uuid.uuid4().hex
        # Создаем тестового пользователя в базе данных
        new_user = Users(
            username=f"testuser-{unique_id}",  
            email=f"testuser-{unique_id}@example.com",
            hashed_password=password_helper.hash("testpassword"), 
            is_active=True,
            is_verified=True,
            is_superuser=False,
            )
        
        db_session.add(new_user)

        await db_session.commit()
        await db_session.refresh(new_user)  # Обновляем объект пользователя после коммита
        return new_user

@pytest_asyncio.fixture
async def client(db_session: AsyncSession):
    async def override_get_user_db():
        yield db_session

    app.dependency_overrides[async_session] = override_get_user_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="https://test"
    ) as client:
        yield client

    app.dependency_overrides.clear()  # Очистка переопределений зависимостей после теста

async def get_user_by_email(db_session: AsyncSession, email: str) -> Users | None:
        result = await db_session.execute(select(Users).where(Users.email == email))
        return result.unique().scalar_one_or_none()

@pytest_asyncio.fixture
async def authorized_client(client: AsyncClient, user):
    response = await client.post(
        "/auth/login",
        data={
            "username": user.email,
            "password": "testpassword",  # тот же пароль, что задан в user
        }
    )
    assert response.status_code in (200, 204), response.text
    yield client

@pytest.mark.asyncio
async def test_login(client, user):
    response = await client.post(
        "/auth/login",
        data={
            "username": user.email,
            "password": "testpassword",  # Используем хэшированный пароль для теста
        }
    )

    # Для CookieTransport fastapi-users возвращает 204
    assert response.status_code == 204, response.text
    # Проверяем, что кука с токеном действительно пришла в ответе
    assert len(response.cookies) > 0  # или конкретно: "fastapiusersauth" in response.cookies

@pytest.mark.asyncio 
async def test_register(client, db_session: AsyncSession):
    unique_id = uuid.uuid4().hex

    username = f"newuser-{unique_id}"
    email = f"newemail-{unique_id}@example.com"
    raw_password = "newpassword"

    response = await client.post(
        "/auth/register",
        json={
            "username": username,
            "email": email,
            "password": raw_password,
        }
    )

    assert response.status_code == 201, response.text

    # Проверяем тело ответа от самого API
    data = response.json()
    assert data["email"] == email
    assert data["username"] == username
    assert "id" in data


    created_user = await get_user_by_email(db_session, email)

    assert created_user is not None
    assert created_user.username == username
    assert created_user.hashed_password != raw_password

@pytest.mark.asyncio
async def test_me(authorized_client: AsyncClient, user):
    response = await authorized_client.get("/auth/me")
    assert response.status_code == 200, response.text
    assert response.json()["email"] == user.email

@pytest.mark.asyncio
async def test_me_unauthenticated(client):
     response = await client.get("/auth/me")
     assert response.status_code == 401, response.text

@pytest.mark.asyncio
async def test_google_oauth_invalid_state(client):
    response = await client.get("/auth/google/callback?state=invalid_state")
    assert response.status_code == 400, response.text

@pytest.mark.asyncio
async def test_google_authorize(client):
    response = await client.get("/auth/google/authorize")

    assert response.status_code == 200, response.text
    data = response.json()
    assert "authorization_url" in data

    parsed_url = urlparse(data["authorization_url"])
    assert parsed_url.netloc == "accounts.google.com"

    query_params = parse_qs(parsed_url.query)
    assert "state" in query_params
    assert "client_id" in query_params
    assert "redirect_uri" in query_params

@pytest.mark.asyncio
async def test_google_callback(client, monkeypatch):
     auth_response = await client.get("/auth/google/authorize")
     auth_url = auth_response.json()["authorization_url"]
     state = parse_qs(urlparse(auth_url).query)["state"][0]

     fake_token_response = {
          "access_token": "fake_access_token",
          "expires_in": 3600,
          "refresh_token": "fake_refresh_token",
     }

     monkeypatch.setattr(
          google_client,
          "get_access_token",
          AsyncMock(return_value=fake_token_response)
     )

     monkeypatch.setattr(
          google_client,
          "get_id_email",
          AsyncMock(return_value=("fakeuser_google1234", "oauth_user@gmail.com"))
     )

     callback_response = await client.get(
          "/auth/google/callback",
          params={"code": "fake_code_from_google", "state": state},
          follow_redirects=False
     )

     assert callback_response.status_code in (200, 204, 302, 307), callback_response.text


     me_response = await client.get("/auth/me")
     assert me_response.status_code == 200
     assert me_response.json()["email"] == "oauth_user@gmail.com"

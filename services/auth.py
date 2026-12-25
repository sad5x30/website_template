# Изменили миксин для ID
from fastapi.params import Depends
from fastapi_users import BaseUserManager, FastAPIUsers, IntegerIDMixin
from fastapi_users.authentication import AuthenticationBackend, CookieTransport, JWTStrategy
from fastapi_users.db import SQLAlchemyUserDatabase
import os

from models import Users, OAuthAccount
from database import get_async_session

from sqlalchemy.ext.asyncio import AsyncSession

import uuid
from typing import Optional
from fastapi import Request
from fastapi_users import exceptions, models

SECRET_KEY = os.getenv("SECRET_KEY", "SUPER_SECRET_KEY_REPLACE_ME_1234567890")

cookie_transport = CookieTransport(cookie_name="template_cookie", cookie_max_age=3600)


async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    yield SQLAlchemyUserDatabase(session, Users, OAuthAccount)
    
def get_jwt_strategy() -> JWTStrategy:
    return JWTStrategy(secret=SECRET_KEY, lifetime_seconds=3600)

auth_backend = AuthenticationBackend(
    name="jwt-cookie",
    transport=cookie_transport,
    get_strategy=get_jwt_strategy,
)

class UserManager(IntegerIDMixin, BaseUserManager[Users, int]):
    reset_password_token_secret = SECRET_KEY
    verification_token_secret = SECRET_KEY

    ...

    async def oauth_callback(
        self,
        oauth_name: str,
        access_token: str,
        account_id: str,
        account_email: str,
        expires_at: Optional[int] = None,
        refresh_token: Optional[str] = None,
        request: Optional[Request] = None,
        *,
        associate_by_email: bool = False,
        is_verified_by_default: bool = False,
    ) -> models.UP:
        try:
            # Если пользователь уже входил через этот OAuth-аккаунт — просто возвращаем его
            user = await self.get_by_oauth_account(oauth_name, account_id)
        except exceptions.UserNotExists:
            try:
                # Проверяем, нет ли уже пользователя с таким email
                user = await self.get_by_email(account_email)
                if not associate_by_email:
                    raise exceptions.UserAlreadyExists()
                user = await self.user_db.add_oauth_account(
                    user,
                    {
                        "oauth_name": oauth_name,
                        "access_token": access_token,
                        "account_id": account_id,
                        "account_email": account_email,
                        "expires_at": expires_at,
                        "refresh_token": refresh_token,
                    },
                )
            except exceptions.UserNotExists:
                # Создаем нового пользователя: генерируем уникальный username
                password = self.password_helper.generate()
                email_prefix = account_email.split("@")[0][:30]  # берем часть до @
                unique_username = f"{email_prefix}_{uuid.uuid4().hex[:8]}"

                user_dict = {
                    "email": account_email,
                    "username": unique_username,
                    "hashed_password": self.password_helper.hash(password),
                    "is_verified": is_verified_by_default,
                }
                user = await self.user_db.create(user_dict)
                user = await self.user_db.add_oauth_account(
                    user,
                    {
                        "oauth_name": oauth_name,
                        "access_token": access_token,
                        "account_id": account_id,
                        "account_email": account_email,
                        "expires_at": expires_at,
                        "refresh_token": refresh_token,
                    },
                )
                await self.on_after_register(user, request)

        return user

    async def on_after_register(self, user: Users, request = None):
        print(f"Пользователь с ID {user.id} успешно зарегистрирован.")

async def get_user_manager(user_db: SQLAlchemyUserDatabase = Depends(get_user_db)):
    yield UserManager(user_db)

fastapi_users = FastAPIUsers[Users, int](
    get_user_manager,
    [auth_backend],
)

current_active_user = fastapi_users.current_user(active=True)


from fastapi_users import schemas
from pydantic import EmailStr
from pydantic import model_validator
import hashlib

# Заменили uuid.UUID на int
class UserRead(schemas.BaseUser[int]):
    username: str

class UserCreate(schemas.BaseUserCreate):
    username: str
    email: EmailStr
    password: str

    @model_validator(mode="before")
    @classmethod
    def create_internal_username(cls, values):
        """The public registration form only needs email and password."""
        if isinstance(values, dict) and not values.get("username") and values.get("email"):
            normalized_email = str(values["email"]).strip().lower()
            email_hash = hashlib.sha256(normalized_email.encode("utf-8")).hexdigest()[:32]
            values["username"] = f"user_{email_hash}"
        return values

class UserUpdate(schemas.BaseUserUpdate):
    username: str | None = None

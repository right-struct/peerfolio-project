from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models import ProjectCategory


class RegisterInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=256)

    @field_validator("name")
    @classmethod
    def valid_name(cls, value):
        if not value.strip():
            raise ValueError("Name cannot be blank")
        return value


class LoginInput(BaseModel):
    email: EmailStr
    password: str


class ProjectInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=2000)
    project_url: str = Field(min_length=1, max_length=2048)
    category: ProjectCategory

    @field_validator("title", "description")
    @classmethod
    def valid_text(cls, value, info):
        minimum = 3 if info.field_name == "title" else 10
        if len(value) < minimum:
            raise ValueError(f"Must contain at least {minimum} characters")
        return value

    @field_validator("project_url")
    @classmethod
    def valid_http_url(cls, value):
        parts = urlsplit(value)
        if parts.scheme not in {"http", "https"} or not parts.netloc:
            raise ValueError("URL must be a valid HTTP(S) URL")
        return value


class FeedbackInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    content: str = Field(min_length=1, max_length=1000)

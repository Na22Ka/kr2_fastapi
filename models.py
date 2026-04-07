from pydantic import BaseModel, Field, field_validator
from typing import Optional
import re

class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Имя пользователя")
    email: str = Field(..., description="Email пользователя")
    age: Optional[int] = Field(None, ge=1, description="Возраст (положительное число)")
    is_subscribed: Optional[bool] = Field(False, description="Подписка на рассылку")
    
    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError("Неверный формат email")
        return v

class CommonHeaders(BaseModel):
    user_agent: str = Field(..., alias="User-Agent", description="User-Agent заголовок")
    accept_language: str = Field(..., alias="Accept-Language", description="Accept-Language заголовок")
    
    @field_validator("accept_language")
    @classmethod
    def validate_accept_language(cls, v: str) -> str:
        pattern = r'^[a-zA-Z-]+(?:,[a-zA-Z-]+(?:;q=[01](?:\.\d{1,3})?)?)*$'
        if not re.match(pattern, v):
            raise ValueError("Неверный формат Accept-Language")
        return v
    
    class Config:
        populate_by_name = True

class LoginRequest(BaseModel):
    username: str
    password: str

class UserProfile(BaseModel):
    user_id: str
    username: str
    message: str = "Profile information"
from fastapi import FastAPI, HTTPException, Request, Response, Depends, Header
from fastapi.responses import JSONResponse
from datetime import datetime, timezone
from typing import Optional

from models import UserCreate, CommonHeaders, LoginRequest, UserProfile
from products import sample_products, get_product_by_id, search_products
from security import (
    authenticate_user, create_session_token, verify_session_token,
    check_session_and_update, update_session_cookie, VALID_USERS
)

app = FastAPI(title="FastAPI Control Work #2", description="Решение контрольной работы")


# Задание 3.1 
@app.post("/create_user")
async def create_user(user: UserCreate):
    """
    Создание пользователя с валидацией данных
    POST /create_user
    """
    return user.model_dump()


# Задание 3.2 
@app.get("/product/{product_id}")
async def get_product(product_id: int):
    """
    Получение информации о товаре по ID
    GET /product/{product_id}
    """
    product = get_product_by_id(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.get("/products/search")
async def search_products_endpoint(
    keyword: str,
    category: Optional[str] = None,
    limit: int = 10
):
    """
    Поиск товаров по ключевому слову и категории
    GET /products/search?keyword=phone&category=Electronics&limit=5
    """
    if limit < 1:
        limit = 10
    if limit > 100:
        limit = 100
    
    results = search_products(keyword, category, limit)
    return results


# Задания 5.1, 5.2, 5.3 
@app.post("/login")
async def login(login_data: LoginRequest, response: Response):
    """
    Аутентификация и установка session_token cookie
    POST /login
    """
    user_id = authenticate_user(login_data.username, login_data.password)
    
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    current_time = int(datetime.now(timezone.utc).timestamp())
    session_token = create_session_token(user_id, current_time)
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=False,  
        max_age=300,   
        samesite="lax"
    )
    
    return {"message": "Login successful", "user_id": user_id}


@app.get("/user")
async def get_user(request: Request, response: Response):
    """
    Защищенный маршрут - получение информации о пользователе
    Задание 5.1, 5.2, 5.3
    """
    user_id, should_update = check_session_and_update(request, response)
    
    if should_update:
        update_session_cookie(response, user_id)
    
    username = None
    for name, data in VALID_USERS.items():
        if str(data["user_id"]) == user_id:
            username = name
            break
    
    return UserProfile(user_id=user_id, username=username or "Unknown")


@app.get("/profile")
async def get_profile(request: Request, response: Response):
    """
    Альтернативный защищенный маршрут для задания 5.2 и 5.3
    """
    user_id, should_update = check_session_and_update(request, response)
    
    if should_update:
        update_session_cookie(response, user_id)
    
    username = None
    for name, data in VALID_USERS.items():
        if str(data["user_id"]) == user_id:
            username = name
            break
    
    return {
        "user_id": user_id,
        "username": username or "Unknown",
        "profile": {
            "email": f"{username}@example.com" if username else "unknown@example.com",
            "created_at": "2024-01-01T00:00:00"
        }
    }


# Задание 5.4 
@app.get("/headers-legacy")
async def get_headers_legacy(
    request: Request,
    user_agent: Optional[str] = Header(None, alias="User-Agent"),
    accept_language: Optional[str] = Header(None, alias="Accept-Language")
):
    """
    Задание 5.4 - Работа с заголовками напрямую
    """
    if user_agent is None:
        raise HTTPException(status_code=400, detail="User-Agent header is required")
    
    if accept_language is None:
        raise HTTPException(status_code=400, detail="Accept-Language header is required")
    
    import re
    pattern = r'^[a-zA-Z-]+(?:,[a-zA-Z-]+(?:;q=[01](?:\.\d{1,3})?)?)*$'
    if not re.match(pattern, accept_language):
        raise HTTPException(status_code=400, detail="Invalid Accept-Language format")
    
    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language
    }


# Задание 5.5 
@app.get("/headers")
async def get_headers(headers: CommonHeaders = Depends()):
    """
    Задание 5.5 - Использование модели CommonHeaders
    GET /headers
    """
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language
    }


@app.get("/info")
async def get_info(response: Response, headers: CommonHeaders = Depends()):
    """
    Задание 5.5 - Расширенный ответ с заголовком X-Server-Time
    GET /info
    """
    current_time = datetime.now(timezone.utc).isoformat()
    response.headers["X-Server-Time"] = current_time
    
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=False)
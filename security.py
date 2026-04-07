import uuid
from datetime import datetime, timezone
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from fastapi import HTTPException, Response, Request
from typing import Optional, Tuple

SECRET_KEY = "your-secret-key-change-in-production-12345"
SALT = "session-salt"

serializer = URLSafeTimedSerializer(SECRET_KEY)

VALID_USERS = {
    "user123": {"password": "password123", "user_id": uuid.uuid4()},
    "alice": {"password": "alice123", "user_id": uuid.uuid4()},
    "bob": {"password": "bob123", "user_id": uuid.uuid4()}
}


def create_session_token(user_id: str, timestamp: int = None) -> str:
    """
    Задание 5.3 - Создание session_token в формате <user_id>.<timestamp>.<signature>
    itsdangerous сам добавляет подпись
    """
    if timestamp is None:
        timestamp = int(datetime.now(timezone.utc).timestamp())
    
    data = f"{user_id}.{timestamp}"
    token = serializer.dumps(data, salt=SALT)
    
    return token


def verify_session_token(token: str) -> Optional[Tuple[str, int]]:
    """
    Задание 5.3 - Проверка session_token
    Возвращает (user_id, timestamp) если валиден, иначе None
    """
    try:
        verified_data = serializer.loads(token, salt=SALT, max_age=None)
        
        parts = verified_data.split('.')
        if len(parts) != 2:
            return None
        
        user_id = parts[0]
        timestamp = int(parts[1])
        
        return user_id, timestamp
        
    except (SignatureExpired, BadSignature, ValueError, IndexError):
        return None


def check_session_and_update(request: Request, response: Response) -> Tuple[str, bool]:
    """
    Задание 5.3 - Проверка сессии и обновление при необходимости
    Возвращает (user_id, should_update) или вызывает HTTPException
    """
    session_token = request.cookies.get("session_token")
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Session expired")
    
    result = verify_session_token(session_token)
    if result is None:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    user_id, last_timestamp = result
    current_time = int(datetime.now(timezone.utc).timestamp())
    time_diff = current_time - last_timestamp
    
    if time_diff > 300:  
        raise HTTPException(status_code=401, detail="Session expired")
    
    should_update = 180 <= time_diff < 300  
    
    return user_id, should_update


def update_session_cookie(response: Response, user_id: str):
    """Обновление cookie сессии"""
    current_time = int(datetime.now(timezone.utc).timestamp())
    new_token = create_session_token(user_id, current_time)
    response.set_cookie(
        key="session_token",
        value=new_token,
        httponly=True,
        secure=False,  
        max_age=300,   
        samesite="lax"
    )


def authenticate_user(username: str, password: str) -> Optional[str]:
    """Аутентификация пользователя"""
    if username in VALID_USERS and VALID_USERS[username]["password"] == password:
        return str(VALID_USERS[username]["user_id"])
    return None
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.db.models import User
from app.schemas.user import UserCreate, UserResponse
from app.schemas.auth import Token, TokenRefresh
from app.utils.hashing import hash_password, verify_password
from app.auth.jwt_handler import create_access_token, create_refresh_token, decode_token
from app.utils.validators import validate_email, validate_password
from app.utils.response import success_response, error_response

router = APIRouter(prefix="/auth", tags=["auth"])

# Signup
@router.post("/signup", response_model=dict)
def signup(user: UserCreate, db: Session = Depends(get_db)):
    # Validate email and password
    validate_email(user.email)
    validate_password(user.password)

    # Check if user already exists
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        return error_response("Email already registered", status.HTTP_400_BAD_REQUEST)

    # Create new user
    new_user = User(email=user.email, password_hash=hash_password(user.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return success_response({"id": new_user.id, "email": new_user.email}, "User created successfully")

# Login
@router.post("/login", response_model=dict)
def login(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.password_hash):
        return error_response("Invalid credentials", status.HTTP_401_UNAUTHORIZED)

    access_token = create_access_token(str(db_user.id))
    refresh_token = create_refresh_token(str(db_user.id))

    return success_response(
        {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        },
        "Login successful"
    )

# Refresh token
@router.post("/refresh", response_model=dict)
def refresh(token_data: TokenRefresh):
    payload = decode_token(token_data.refresh_token)
    if not payload or payload.get("type") != "refresh":
        return error_response("Invalid refresh token", status.HTTP_401_UNAUTHORIZED)

    access_token = create_access_token(payload.get("sub"))
    refresh_token = create_refresh_token(payload.get("sub"))

    return success_response(
        {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        },
        "Token refreshed successfully"
    )

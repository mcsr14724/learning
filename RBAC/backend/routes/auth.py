from fastapi import APIRouter, Depends, HTTPException, status, Security
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
from backend.models.user import get_user, get_user_permissions
from backend.core.security import (
    verify_password,
    create_access_token,
)
from backend.schemas.auth import Token, UserResponse
from backend.dependencies.authorization import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post("/token", response_model=Token)
async def login(
    form_data = Annotated[OAuth2PasswordRequestForm, Depends()]
):

    # 1. Find user
    user = get_user(form_data.user_id)

    # 2. Verify credentials
    if (
        user is None
        or not verify_password(
            form_data.password,
            user.hashed_password
        )
        or user.disabled
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect user_id or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. Retrieve permissions based on role
    permissions = get_user_permissions(user)

    # 4. Generate JWT
    access_token = create_access_token(
        data={
            "sub": user.user_id,
            "role":user.role,
            "scopes": permissions,
        }
    )

    # 5. Return token
    return {
        "access_token": access_token,
        "token_type": "bearer",
    }


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user = Security(get_current_user),
):
    return current_user
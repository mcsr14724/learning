import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import (
    OAuth2PasswordBearer,
    SecurityScopes,
)

from backend.core.config import SECRET_KEY, ALGORITHM
from backend.models.user import get_user


# Define all available OAuth2 scopes
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/token",
    scopes={
        "contracts:read": "Read contracts",
        "contracts:create": "Create contracts",
        "contracts:update": "Update contracts",
        "contracts:delete": "Delete contracts",
        "contracts:approve": "Approve contracts",
    },
)

async def get_current_user(
    security_scopes: SecurityScopes,
    token: str = Depends(oauth2_scheme),
):
    # Prepare authentication error
    authenticate_value = "Bearer"

    if security_scopes.scopes:
        authenticate_value = (
            f'Bearer scope="{security_scopes.scope_str}"'
        )

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": authenticate_value},
    )

    try:
        # 1. Decode and verify JWT
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        # 2. Extract user_id
        user_id = payload.get("sub")

        if user_id is None:
            raise credentials_exception

        # 3. Extract granted scopes
        token_scopes = payload.get("scopes", [])

        if not isinstance(token_scopes, list):
            raise credentials_exception

    except jwt.InvalidTokenError:
        raise credentials_exception

    # 4. Retrieve user
    user = get_user(user_id)

    if user is None or user.disabled:
        raise credentials_exception

    # 5. Verify required scopes
    if not all(
        scope in token_scopes
        for scope in security_scopes.scopes
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
            headers={"WWW-Authenticate": authenticate_value},
        )
    
    # 6. Return authenticated user
    return user
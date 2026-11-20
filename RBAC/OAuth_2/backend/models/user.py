from dataclasses import dataclass

@dataclass
class user:
    user_id: str
    full_name: str
    email: str
    hashed_password: str
    role: str
    disabled: bool = False

ROLE_PERMISSIONS = {
    "admin": [
        "contracts:read",
        "contracts:create",
        "contracts:update",
        "contracts:delete",
        "contracts:approve",
    ],

    "contract_manager": [
        "contracts:read",
        "contracts:create",
        "contracts:update",
    ],

    "reviewer": [
        "contracts:read",
        "contracts:approve",
    ],

    "viewer": [
        "contracts:read",
    ],
}

user_db=dict()

def get_user(user_id: str)->user:
    return user_db.get(user_id)

def get_user_permissions(user_id:str)->list:
    active_user=get_user(user_id)
    if active_user:
        return ROLE_PERMISSIONS.get(active_user.role, [])
    return list()
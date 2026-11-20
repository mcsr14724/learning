from fastapi import FastAPI

from backend.routes import auth, contracts
from backend.models.user import user, user_db
from backend.core.security import hash_password

app = FastAPI(
    title="FastAPI OAuth2 RBAC",
    description="Role-Based Access Control using OAuth2 and JWT",
    version="1.0.0",
)

# Create demo users
def initialize_users():

    demo_users = [
        user(
            username="admin",
            full_name="Admin user",
            email="admin@example.com",
            hashed_password=hash_password("admin123"),
            role="admin",
        ),
        user(
            username="manager",
            full_name="Contract Manager",
            email="manager@example.com",
            hashed_password=hash_password("manager123"),
            role="contract_manager",
        ),
        user(
            username="reviewer",
            full_name="Reviewer user",
            email="reviewer@example.com",
            hashed_password=hash_password("reviewer123"),
            role="reviewer",
        ),
        user(
            username="viewer",
            full_name="Viewer user",
            email="viewer@example.com",
            hashed_password=hash_password("viewer123"),
            role="viewer",
        ),
    ]

    for active_user in demo_users:
        user_db[active_user.username] = active_user

initialize_users()

# Register routers
app.include_router(auth.router)
app.include_router(contracts.router)

@app.get("/")
async def root():
    return {"message": "OAuth2 RBAC API is running"}
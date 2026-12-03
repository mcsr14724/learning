from mcp.server import MCPServer
from pydantic import BaseModel
from typing import Literal, Optional
from uuid import uuid4, UUID

server = MCPServer(
    name="MCP_SERVER_1"
)

class User(BaseModel):
    id: UUID = uuid4()
    username: str
    role: Literal["admin", "user", "guest"]
    description: Optional[str] = None
    contact: Optional[str] = None
    active: bool = True

class Policy(BaseModel):
    id: UUID = uuid4()
    role: Literal["admin", "user", "guest"]
    policy: str

users = dict()
policy = dict()

ADMIN_POLICY = '''Administrators are responsible for managing organizational operations, 
maintaining system security, ensuring compliance with company policies, 
and overseeing employee activities. They must protect confidential information and use organizational resources responsibly.'''

USER_POLICY = '''Users must follow organizational rules, 
maintain professional conduct, protect company information, respect workplace policies, 
and use organizational resources only for authorized business purposes.'''

GUEST_POLICY = '''Guests must comply with organizational guidelines, respect employee privacy, 
maintain confidentiality of any information they encounter, and follow visitor safety and security procedures while on company premises.'''

policy["admin"] = Policy(role="admin", policy=ADMIN_POLICY)
policy["user"] = Policy(role="user", policy=USER_POLICY)
policy["guest"] = Policy(role="guest", policy=GUEST_POLICY)

# TOOLS

@server.tool()
def create_user(user: User):
    users[user.id] = user
    return {"message": "User created successfully", "user_id": user.id}

@server.tool()
def list_users():
    return list(users.values())

@server.tool()
def get_user(user_id: UUID):
    return users.get(user_id)

@server.tool()
def update_user(user: User):
    if user.id not in users.keys():
        return {"message": "User not found", "user_id": user.id}
    users[user.id] = user
    return {"message": "User updated successfully", "user_id": user.id}

@server.tool()
def deactivate_user(user_id: UUID):
    user = users.get(user_id)
    if user:
        user.active = False
        return {"message": "User deactivated successfully", "user_id": user.id}
    return {"message": "User not found", "user_id": user_id}

@server.tool()
def reactivate_user(user_id: UUID):
    user = users.get(user_id)
    if user:
        user.active = True
        return {"message": "User reactivated successfully", "user_id": user.id}
    return {"message": "User not found", "user_id": user_id}

@server.tool()
def delete_user(user_id: UUID):
    user = users.get(user_id)
    if user:
        del users[user.id]
        return {"message": "User deleted successfully", "user_id": user.id}
    return {"message": "User not found", "user_id": user_id}

@server.resource(uri="/policy/{role}")
def get_policy(role: Literal["admin", "user", "guest"]):
    '''Returns the policy for the specified role.'''
    return policy.get(role)

@server.prompt()
def summary_prompt(policy:str):
    '''Summarizes the policy for the specified role.'''
    return f"Please summarize the following policy: {policy}"

if __name__ == "__main__":
    server.run(transport="streamable-http")
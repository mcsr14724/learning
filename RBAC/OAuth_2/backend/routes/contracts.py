from fastapi import APIRouter, Security

from backend.dependencies.authorization import get_current_user

router = APIRouter(
    prefix="/contracts",
    tags=["Contracts"],
)

@router.get("/")
async def read_contracts(
    current_user=Security(
        get_current_user,
        scopes=["contracts:read"],
    ),
):
    return {
        "message": "Contracts retrieved successfully",
        "user": current_user.user_id,
    }

@router.post("/")
async def create_contract(
    current_user=Security(
        get_current_user,
        scopes=["contracts:create"],
    ),
):
    return {
        "message": "Contract created successfully",
        "user": current_user.user_id,
    }

@router.put("/{contract_id}")
async def update_contract(
    contract_id: int,
    current_user=Security(
        get_current_user,
        scopes=["contracts:update"],
    ),
):
    return {
        "message": f"Contract {contract_id} updated",
        "user": current_user.user_id,
    }

@router.delete("/{contract_id}")
async def delete_contract(
    contract_id: int,
    current_user=Security(
        get_current_user,
        scopes=["contracts:delete"],
    ),
):
    return {
        "message": f"Contract {contract_id} deleted",
        "user": current_user.user_id,
    }

@router.post("/{contract_id}/approve")
async def approve_contract(
    contract_id: int,
    current_user=Security(
        get_current_user,
        scopes=["contracts:approve"],
    ),
):
    return {
        "message": f"Contract {contract_id} approved",
        "user": current_user.user_id,
    }
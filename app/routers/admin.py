from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db import get_db
from app.crud.admin import admin_crud
from app.schemas import UserCreate, UserUpdate, MessageResponse
from pydantic import BaseModel

router = APIRouter()

# Request/Response models for admin endpoints
class GenerateDiscountCodeRequest(BaseModel):
    nth_order: int

@router.post("/admin/discount-code/generate")
async def generate_discount_code(
    nth_order: int = Query(..., description="Generate discount code for every nth order (e.g., 5)"),
    db: Session = Depends(get_db)
):
    """Generate a new discount code if eligible"""
    try:
        result = admin_crud.generate_discount_code_with_validation(db=db, nth_order=nth_order)
        return {
            "message": "Discount code generated successfully",
            "discount_code": result
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating discount code: {str(e)}")

@router.get("/admin/summary")
async def get_admin_summary(db: Session = Depends(get_db)):
    """Get comprehensive admin summary"""
    try:
        summary = admin_crud.get_admin_summary(db=db)
        return {
            "message": "Admin summary retrieved successfully",
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving admin summary: {str(e)}")

# Legacy endpoints for backward compatibility
@router.get("/admin/users", response_model=List[dict])
async def get_all_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """Get all users (admin only)"""
    try:
        users = admin_crud.get_all_users(db=db, skip=skip, limit=limit)
        return [
            {
                "id": user.id,
                "email": user.email,
                "created_at": user.created_at.isoformat() if user.created_at else None
            }
            for user in users
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving users: {str(e)}")

@router.get("/admin/users/{user_id}", response_model=dict)
async def get_user_by_id(user_id: int, db: Session = Depends(get_db)):
    """Get user by ID (admin only)"""
    try:
        user = admin_crud.get_user_by_id(db=db, user_id=user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {
            "id": user.id,
            "email": user.email,
            "created_at": user.created_at.isoformat() if user.created_at else None
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving user: {str(e)}")

@router.post("/admin/users", response_model=MessageResponse)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create new user (admin only)"""
    try:
        admin_crud.create_user(db=db, user=user)
        return {"message": "User created successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")

@router.put("/admin/users/{user_id}", response_model=MessageResponse)
async def update_user(
    user_id: int, 
    user: UserUpdate, 
    db: Session = Depends(get_db)
):
    """Update user (admin only)"""
    try:
        updated_user = admin_crud.update_user(db=db, user_id=user_id, user=user)
        if not updated_user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {"message": "User updated successfully"}
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating user: {str(e)}")

@router.delete("/admin/users/{user_id}", response_model=MessageResponse)
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    """Delete user (admin only)"""
    try:
        success = admin_crud.delete_user(db=db, user_id=user_id)
        if not success:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {"message": "User deleted successfully"}
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting user: {str(e)}")

@router.get("/admin/stats", response_model=dict)
async def get_system_stats(db: Session = Depends(get_db)):
    """Get system statistics (admin only)"""
    try:
        stats = admin_crud.get_system_stats(db=db)
        return {
            "message": "System stats retrieved successfully",
            "stats": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving system stats: {str(e)}")

@router.get("/admin/orders", response_model=List[dict])
async def get_all_orders(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """Get all orders (admin only)"""
    try:
        orders = admin_crud.get_all_orders(db=db, skip=skip, limit=limit)
        return [
            {
                "id": order.id,
                "user_id": order.user_id,
                "cart_id": order.cart_id,
                "total_amount": order.total_amount,
                "discount_applied": order.discount_applied,
                "created_at": order.created_at.isoformat() if order.created_at else None
            }
            for order in orders
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving orders: {str(e)}") 
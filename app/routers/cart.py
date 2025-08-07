from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db import get_db
from app.crud.cart import cart_crud
from app.schemas import MessageResponse
from pydantic import BaseModel

router = APIRouter()

# Request/Response models for cart endpoints
class AddToCartRequest(BaseModel):
    user_id: int
    product_id: int
    quantity: int

class CheckoutRequest(BaseModel):
    user_id: int
    discount_code: Optional[str] = None

@router.post("/cart/add")
async def add_to_cart(
    request: AddToCartRequest,
    db: Session = Depends(get_db)
):
    """Add item to cart or update quantity if already exists"""
    try:
        result = cart_crud.add_item_to_cart_full(
            db=db,
            user_id=request.user_id,
            product_id=request.product_id,
            quantity=request.quantity
        )
        return {
            "message": "Item added to cart successfully",
            "cart": result
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding item to cart: {str(e)}")

@router.get("/cart/{user_id}")
async def get_cart(user_id: int, db: Session = Depends(get_db)):
    """Get user's active cart with items"""
    try:
        cart = cart_crud.get_user_cart(db=db, user_id=user_id)
        return {
            "message": "Cart retrieved successfully",
            "cart": cart
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving cart: {str(e)}")

@router.post("/cart/checkout")
async def checkout_cart(
    request: CheckoutRequest,
    db: Session = Depends(get_db)
):
    """Checkout cart and create order"""
    try:
        result = cart_crud.checkout_cart(
            db=db,
            user_id=request.user_id,
            discount_code=request.discount_code
        )
        return {
            "message": "Order created successfully",
            "order": result
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error during checkout: {str(e)}") 
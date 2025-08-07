from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional, Dict, Any
from app.models import User, Product, Cart, CartItem, Order, OrderItem, DiscountCode
from app.schemas import UserCreate, UserUpdate
from fastapi import HTTPException
import uuid
import string
import random

class AdminCRUD:
    """CRUD operations for admin functionality"""
    
    @staticmethod
    def should_generate_discount(nth: int, db: Session) -> bool:
        """Returns True if total orders % nth == 0"""
        total_orders = AdminCRUD.get_total_orders(db)
        return total_orders % nth == 0
    
    @staticmethod
    def generate_discount_code(trigger_order_number: int, db: Session) -> DiscountCode:
        """Generates a new code like SAVE10-ABCD23, saves it with used=False"""
        # Generate unique discount code
        while True:
            code_string = AdminCRUD.generate_discount_code_string()
            existing_code = db.query(DiscountCode).filter(DiscountCode.code == code_string).first()
            if not existing_code:
                break
        
        # Create new discount code
        discount_code = DiscountCode(
            code=code_string,
            used=False,
            trigger_order_number=trigger_order_number
        )
        
        db.add(discount_code)
        db.commit()
        db.refresh(discount_code)
        
        return discount_code
    
    @staticmethod
    def get_admin_summary(db: Session) -> dict:
        """Returns comprehensive admin summary with all required metrics"""
        total_orders = AdminCRUD.get_total_orders(db)
        total_items_sold = AdminCRUD.get_total_items_sold(db)
        total_revenue = AdminCRUD.get_total_revenue(db)
        discount_codes = AdminCRUD.get_all_discount_codes(db)
        total_discount_given = AdminCRUD.get_total_discount_given(db)
        
        return {
            "total_orders": total_orders,
            "total_items_sold": total_items_sold,
            "total_revenue": total_revenue,
            "discount_codes": discount_codes,
            "total_discount_given": total_discount_given
        }
    
    @staticmethod
    def get_total_orders(db: Session) -> int:
        """Get total number of orders in the system"""
        return db.query(Order).count()
    
    @staticmethod
    def get_total_items_sold(db: Session) -> int:
        """Get total number of items sold"""
        result = db.query(func.sum(OrderItem.quantity)).scalar()
        return result if result else 0
    
    @staticmethod
    def get_total_revenue(db: Session) -> float:
        """Get total revenue from all orders"""
        result = db.query(func.sum(Order.total_amount)).scalar()
        return float(result) if result else 0.0
    
    @staticmethod
    def get_total_discount_given(db: Session) -> float:
        """Get total discount amount given (sum of all 10% amounts from applicable orders)"""
        orders_with_discount = db.query(Order).filter(Order.discount_applied == True).all()
        total_discount = 0.0
        
        for order in orders_with_discount:
            # Calculate original amount from order items
            original_amount = 0.0
            for item in order.order_items:
                original_amount += item.price_at_purchase * item.quantity
            
            # Discount is the difference between original and final amount
            discount_amount = original_amount - order.total_amount
            total_discount += discount_amount
        
        return total_discount
    
    @staticmethod
    def get_all_discount_codes(db: Session) -> List[Dict[str, Any]]:
        """Get all discount codes with their status"""
        codes = db.query(DiscountCode).all()
        return [
            {
                "code": code.code,
                "used": code.used,
                "trigger_order_number": code.trigger_order_number,
                "created_at": code.created_at.isoformat() if code.created_at else None
            }
            for code in codes
        ]
    
    @staticmethod
    def generate_discount_code_string() -> str:
        """Generate a random discount code string"""
        # Generate a random 6-character alphanumeric string
        chars = string.ascii_uppercase + string.digits
        random_suffix = ''.join(random.choice(chars) for _ in range(6))
        return f"SAVE10-{random_suffix}"
    
    @staticmethod
    def generate_discount_code_with_validation(db: Session, nth_order: int) -> Dict[str, Any]:
        """Generate a new discount code if eligible"""
        total_orders = AdminCRUD.get_total_orders(db)
        
        # Check if eligible to generate discount code
        if not AdminCRUD.should_generate_discount(nth_order, db):
            raise HTTPException(
                status_code=400,
                detail=f"Not eligible to generate discount code yet. Current orders: {total_orders}, required: {nth_order}"
            )
        
        # Generate discount code
        trigger_order_number = total_orders + nth_order
        discount_code = AdminCRUD.generate_discount_code(trigger_order_number, db)
        
        return {
            "code": discount_code.code,
            "trigger_order_number": discount_code.trigger_order_number,
            "created_at": discount_code.created_at.isoformat() if discount_code.created_at else None
        }
    
    # Legacy methods for backward compatibility
    @staticmethod
    def get_all_users(db: Session, skip: int = 0, limit: int = 100):
        """Get all users with pagination"""
        return db.query(User).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int):
        """Get user by ID"""
        return db.query(User).filter(User.id == user_id).first()
    
    @staticmethod
    def create_user(db: Session, user: UserCreate):
        """Create new user"""
        db_user = User(email=user.email)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    
    @staticmethod
    def update_user(db: Session, user_id: int, user: UserUpdate):
        """Update user"""
        db_user = db.query(User).filter(User.id == user_id).first()
        if not db_user:
            return None
        
        if user.email is not None:
            db_user.email = user.email
        
        db.commit()
        db.refresh(db_user)
        return db_user
    
    @staticmethod
    def delete_user(db: Session, user_id: int):
        """Delete user"""
        db_user = db.query(User).filter(User.id == user_id).first()
        if not db_user:
            return False
        
        db.delete(db_user)
        db.commit()
        return True
    
    @staticmethod
    def get_system_stats(db: Session):
        """Get system statistics"""
        return AdminCRUD.get_admin_summary(db)
    
    @staticmethod
    def get_all_orders(db: Session, skip: int = 0, limit: int = 100):
        """Get all orders with pagination"""
        return db.query(Order).offset(skip).limit(limit).all()

# Create instance
admin_crud = AdminCRUD() 
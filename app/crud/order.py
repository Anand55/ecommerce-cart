from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Optional, Dict, Any
from app.models import User, Product, Cart, CartItem, Order, OrderItem, DiscountCode
from app.schemas import UserCreate, UserUpdate
from fastapi import HTTPException

class OrderCRUD:
    """CRUD operations for order management"""
    
    @staticmethod
    def checkout_cart(user_id: int, discount_code: Optional[str], db: Session) -> Order:
        """Validates active cart exists and has items. Calculates total price using Product table.
        If discount code is provided, checks if it exists, not used, and is the latest generated code.
        Applies 10% discount and marks code as used. Creates Order, OrderItems (snapshots name/price), 
        and updates cart status. Returns created Order."""
        
        # Get active cart
        cart = db.query(Cart).filter(
            and_(Cart.user_id == user_id, Cart.is_checked_out == False)
        ).first()
        
        if not cart:
            raise HTTPException(status_code=404, detail="No active cart found")
        
        # Get cart items
        cart_items = db.query(CartItem).filter(CartItem.cart_id == cart.id).all()
        if not cart_items:
            raise HTTPException(status_code=400, detail="Cart is empty")
        
        # Calculate total price using Product table
        total_amount = 0.0
        order_items_data = []
        
        for item in cart_items:
            product = db.query(Product).filter(Product.id == item.product_id).first()
            if product:
                item_total = product.price * item.quantity
                total_amount += item_total
                
                order_items_data.append({
                    "product_name": product.name,
                    "quantity": item.quantity,
                    "price_at_purchase": product.price
                })
        
        # Apply discount if provided
        discount_applied = False
        discount_code_obj = None
        
        if discount_code:
            if OrderCRUD.is_discount_code_valid(discount_code, db):
                discount_code_obj = OrderCRUD.get_latest_discount_code(db)
                if discount_code_obj and discount_code_obj.code == discount_code:
                    # Apply 10% discount
                    discount_amount = total_amount * 0.10
                    total_amount -= discount_amount
                    discount_applied = True
                    
                    # Mark code as used
                    discount_code_obj.used = True
            else:
                raise HTTPException(status_code=400, detail="Invalid or already used discount code")
        
        # Create Order with transaction
        try:
            order = Order(
                user_id=user_id,
                cart_id=cart.id,
                total_amount=total_amount,
                discount_applied=discount_applied,
                discount_code_id=discount_code_obj.id if discount_code_obj else None
            )
            db.add(order)
            db.commit()
            db.refresh(order)
            
            # Create OrderItems (snapshots name/price)
            for item_data in order_items_data:
                order_item = OrderItem(
                    order_id=order.id,
                    product_name=item_data["product_name"],
                    quantity=item_data["quantity"],
                    price_at_purchase=item_data["price_at_purchase"]
                )
                db.add(order_item)
            
            # Update cart status
            cart.is_checked_out = True
            
            # Update discount code if used
            if discount_code_obj and discount_applied:
                discount_code_obj.used_by_order_id = order.id
            
            db.commit()
            
            return order
            
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Error during checkout: {str(e)}")
    
    @staticmethod
    def is_discount_code_valid(code: str, db: Session) -> bool:
        """Code exists, not used, and is the latest generated code."""
        # Check if code exists and is not used
        discount_code = db.query(DiscountCode).filter(
            and_(DiscountCode.code == code, DiscountCode.used == False)
        ).first()
        
        if not discount_code:
            return False
        
        # Check if it's the latest generated code
        latest_code = OrderCRUD.get_latest_discount_code(db)
        if not latest_code or latest_code.id != discount_code.id:
            return False
        
        return True
    
    @staticmethod
    def get_latest_discount_code(db: Session) -> Optional[DiscountCode]:
        """Returns the most recently created code by created_at."""
        return db.query(DiscountCode).order_by(DiscountCode.created_at.desc()).first()
    
    @staticmethod
    def get_order_by_id(db: Session, order_id: int):
        """Get order by ID"""
        return db.query(Order).filter(Order.id == order_id).first()
    
    @staticmethod
    def get_orders_by_user_id(db: Session, user_id: int, skip: int = 0, limit: int = 100):
        """Get orders by user ID with pagination"""
        return db.query(Order).filter(Order.user_id == user_id).offset(skip).limit(limit).all()
    
    @staticmethod
    def create_order_from_cart(db: Session, user_id: int, cart_id: int):
        """Create order from cart"""
        # This is now handled by checkout_cart method
        pass
    
    @staticmethod
    def update_order_status(db: Session, order_id: int, status: str):
        """Update order status"""
        # TODO: Implement order status update logic
        pass
    
    @staticmethod
    def cancel_order(db: Session, order_id: int):
        """Cancel order"""
        # TODO: Implement order cancellation logic
        pass
    
    @staticmethod
    def get_order_history(db: Session, user_id: int, skip: int = 0, limit: int = 100):
        """Get order history for user"""
        return db.query(Order).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).offset(skip).limit(limit).all()

# Create instance
order_crud = OrderCRUD() 
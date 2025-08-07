from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional, Dict, Any
from app.models import User, Product, Cart, CartItem, Order, OrderItem, DiscountCode
from app.schemas import UserCreate, UserUpdate
from fastapi import HTTPException

class CartCRUD:
    """CRUD operations for cart management"""
    
    @staticmethod
    def get_or_create_active_cart(user_id: int, db: Session) -> Cart:
        """Returns existing unchecked-out cart, or creates a new one."""
        cart = db.query(Cart).filter(
            and_(Cart.user_id == user_id, Cart.is_checked_out == False)
        ).first()
        
        if not cart:
            cart = Cart(user_id=user_id, is_checked_out=False)
            db.add(cart)
            db.commit()
            db.refresh(cart)
        
        return cart
    
    @staticmethod
    def add_item_to_cart(cart: Cart, product_id: int, quantity: int, db: Session):
        """Increments quantity if item already exists. Validates that product exists."""
        # Validate product exists
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        # Check if product already in cart
        existing_item = db.query(CartItem).filter(
            and_(CartItem.cart_id == cart.id, CartItem.product_id == product_id)
        ).first()
        
        if existing_item:
            # Update quantity
            existing_item.quantity += quantity
            db.commit()
            db.refresh(existing_item)
        else:
            # Add new item
            cart_item = CartItem(
                cart_id=cart.id,
                product_id=product_id,
                quantity=quantity
            )
            db.add(cart_item)
            db.commit()
            db.refresh(cart_item)
    
    @staticmethod
    def get_cart_items(cart_id: int, db: Session) -> List[CartItem]:
        """Returns all items in the given cart."""
        return db.query(CartItem).filter(CartItem.cart_id == cart_id).all()
    
    @staticmethod
    def get_active_cart_by_user_id(db: Session, user_id: int) -> Optional[Cart]:
        """Get active (unchecked out) cart by user ID"""
        return db.query(Cart).filter(
            and_(Cart.user_id == user_id, Cart.is_checked_out == False)
        ).first()
    
    @staticmethod
    def create_cart(db: Session, user_id: int) -> Cart:
        """Create a new cart for user"""
        cart = Cart(user_id=user_id, is_checked_out=False)
        db.add(cart)
        db.commit()
        db.refresh(cart)
        return cart
    
    @staticmethod
    def get_product_by_id(db: Session, product_id: int) -> Optional[Product]:
        """Get product by ID"""
        return db.query(Product).filter(Product.id == product_id).first()
    
    @staticmethod
    def get_cart_item(db: Session, cart_id: int, product_id: int) -> Optional[CartItem]:
        """Get cart item by cart_id and product_id"""
        return db.query(CartItem).filter(
            and_(CartItem.cart_id == cart_id, CartItem.product_id == product_id)
        ).first()
    
    @staticmethod
    def add_item_to_cart_full(db: Session, user_id: int, product_id: int, quantity: int) -> Dict[str, Any]:
        """Add item to cart or update quantity if already exists"""
        # Get or create active cart
        cart = CartCRUD.get_or_create_active_cart(user_id, db)
        
        # Add item to cart
        CartCRUD.add_item_to_cart(cart, product_id, quantity, db)
        
        # Return updated cart items
        return CartCRUD.get_cart_items_with_products(db, cart.id)
    
    @staticmethod
    def get_cart_items_with_products(db: Session, cart_id: int) -> Dict[str, Any]:
        """Get cart items with product details"""
        cart_items = db.query(CartItem).filter(CartItem.cart_id == cart_id).all()
        
        items = []
        total_amount = 0.0
        
        for item in cart_items:
            product = db.query(Product).filter(Product.id == item.product_id).first()
            if product:
                item_total = product.price * item.quantity
                total_amount += item_total
                
                items.append({
                    "id": item.id,
                    "product_id": item.product_id,
                    "product_name": product.name,
                    "product_price": product.price,
                    "quantity": item.quantity,
                    "item_total": item_total
                })
        
        return {
            "cart_id": cart_id,
            "items": items,
            "total_amount": total_amount,
            "item_count": len(items)
        }
    
    @staticmethod
    def get_user_cart(db: Session, user_id: int) -> Dict[str, Any]:
        """Get user's active cart with items"""
        cart = CartCRUD.get_active_cart_by_user_id(db, user_id)
        
        if not cart:
            return {
                "cart_id": None,
                "items": [],
                "total_amount": 0.0,
                "item_count": 0
            }
        
        return CartCRUD.get_cart_items_with_products(db, cart.id)
    
    @staticmethod
    def get_latest_discount_code(db: Session) -> Optional[DiscountCode]:
        """Get the latest generated discount code"""
        return db.query(DiscountCode).order_by(DiscountCode.created_at.desc()).first()
    
    @staticmethod
    def validate_discount_code(db: Session, discount_code: str) -> Optional[DiscountCode]:
        """Validate discount code exists, is unused, and is the latest"""
        code = db.query(DiscountCode).filter(
            and_(DiscountCode.code == discount_code, DiscountCode.used == False)
        ).first()
        
        if not code:
            return None
        
        # Check if it's the latest generated code
        latest_code = CartCRUD.get_latest_discount_code(db)
        if not latest_code or latest_code.id != code.id:
            return None
        
        return code
    
    @staticmethod
    def get_user_order_count(db: Session, user_id: int) -> int:
        """Get count of orders for user"""
        return db.query(Order).filter(Order.user_id == user_id).count()
    
    @staticmethod
    def checkout_cart(db: Session, user_id: int, discount_code: Optional[str] = None) -> Dict[str, Any]:
        """Checkout cart and create order"""
        # Get active cart
        cart = CartCRUD.get_active_cart_by_user_id(db, user_id)
        if not cart:
            raise HTTPException(status_code=404, detail="No active cart found")
        
        # Get cart items
        cart_items = db.query(CartItem).filter(CartItem.cart_id == cart.id).all()
        if not cart_items:
            raise HTTPException(status_code=400, detail="Cart is empty")
        
        # Calculate total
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
            discount_code_obj = CartCRUD.validate_discount_code(db, discount_code)
            if discount_code_obj:
                # Check if this is the trigger order number
                user_order_count = CartCRUD.get_user_order_count(db, user_id)
                if user_order_count + 1 == discount_code_obj.trigger_order_number:
                    discount_amount = total_amount * 0.10  # 10% discount
                    total_amount -= discount_amount
                    discount_applied = True
                else:
                    raise HTTPException(
                        status_code=400, 
                        detail=f"Discount code valid for {discount_code_obj.trigger_order_number}th order, this is order #{user_order_count + 1}"
                    )
            else:
                raise HTTPException(status_code=400, detail="Invalid or already used discount code")
        
        # Create order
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
        
        # Create order items
        for item_data in order_items_data:
            order_item = OrderItem(
                order_id=order.id,
                product_name=item_data["product_name"],
                quantity=item_data["quantity"],
                price_at_purchase=item_data["price_at_purchase"]
            )
            db.add(order_item)
        
        # Mark cart as checked out
        cart.is_checked_out = True
        
        # Mark discount code as used if applied
        if discount_code_obj and discount_applied:
            discount_code_obj.used = True
            discount_code_obj.used_by_order_id = order.id
        
        db.commit()
        
        return {
            "order_id": order.id,
            "total_amount": total_amount,
            "discount_applied": discount_applied,
            "discount_code": discount_code if discount_applied else None,
            "items": order_items_data,
            "item_count": len(order_items_data)
        }

# Create instance
cart_crud = CartCRUD() 
#!/usr/bin/env python3
"""
Script to add test data for the e-commerce cart system
"""
from sqlalchemy.orm import Session
from app.db import SessionLocal, create_tables
from app.models import User, Product, DiscountCode
from app.crud.cart import cart_crud

def create_test_data():
    """Create test data for the e-commerce system"""
    db = SessionLocal()
    
    try:
        # Create tables if they don't exist
        create_tables()
        
        # Create test users with password hashes
        from app.auth import get_password_hash
        
        users = [
            User(email="user1@example.com", password_hash=get_password_hash("password123"), is_active=True),
            User(email="user2@example.com", password_hash=get_password_hash("password123"), is_active=True),
            User(email="user3@example.com", password_hash=get_password_hash("password123"), is_active=True)
        ]
        
        for user in users:
            existing_user = db.query(User).filter(User.email == user.email).first()
            if not existing_user:
                db.add(user)
        
        # Create test products
        products = [
            Product(name="Laptop", price=999.99),
            Product(name="Mouse", price=29.99),
            Product(name="Keyboard", price=79.99),
            Product(name="Monitor", price=299.99),
            Product(name="Headphones", price=149.99)
        ]
        
        for product in products:
            existing_product = db.query(Product).filter(Product.name == product.name).first()
            if not existing_product:
                db.add(product)
        
        # Create test discount codes
        discount_codes = [
            DiscountCode(code="SAVE10", trigger_order_number=5),
            DiscountCode(code="WELCOME20", trigger_order_number=1),
            DiscountCode(code="LOYALTY15", trigger_order_number=10)
        ]
        
        for discount_code in discount_codes:
            existing_code = db.query(DiscountCode).filter(DiscountCode.code == discount_code.code).first()
            if not existing_code:
                db.add(discount_code)
        
        db.commit()
        print("✅ Test data created successfully!")
        
        # Print created data
        print("\n📊 Created Data Summary:")
        print(f"Users: {db.query(User).count()}")
        print(f"Products: {db.query(Product).count()}")
        print(f"Discount Codes: {db.query(DiscountCode).count()}")
        
        # Show products
        print("\n🛍️ Available Products:")
        for product in db.query(Product).all():
            print(f"  - {product.name}: ${product.price}")
        
        # Show discount codes
        print("\n🎫 Available Discount Codes:")
        for code in db.query(DiscountCode).all():
            print(f"  - {code.code}: Valid for {code.trigger_order_number}th order")
        
    except Exception as e:
        print(f"❌ Error creating test data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_test_data() 
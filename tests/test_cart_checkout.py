import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.db import get_db
from app.models import Base, User, Product, Cart, CartItem, Order, OrderItem, DiscountCode
from app.crud.cart import cart_crud
from app.crud.admin import admin_crud
import json

# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create all tables
Base.metadata.create_all(bind=engine)

def override_get_db():
    """Override the database dependency for testing"""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# Override the database dependency
app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def db_session():
    """Create a database session for testing"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def client():
    """Create a test client"""
    return TestClient(app)

@pytest.fixture
def test_data(db_session):
    """Create test data: users and products"""
    # Clear existing data first
    db_session.query(OrderItem).delete()
    db_session.query(Order).delete()
    db_session.query(CartItem).delete()
    db_session.query(Cart).delete()
    db_session.query(DiscountCode).delete()
    db_session.query(Product).delete()
    db_session.query(User).delete()
    db_session.commit()
    
    # Create test users with password hashes
    from app.auth import get_password_hash
    
    users = [
        User(email="testuser1@example.com", password_hash=get_password_hash("password123"), is_active=True),
        User(email="testuser2@example.com", password_hash=get_password_hash("password123"), is_active=True),
        User(email="testuser3@example.com", password_hash=get_password_hash("password123"), is_active=True)
    ]
    
    for user in users:
        db_session.add(user)
    
    # Create test products
    products = [
        Product(name="Laptop", price=999.99),
        Product(name="Mouse", price=29.99),
        Product(name="Keyboard", price=79.99),
        Product(name="Monitor", price=299.99)
    ]
    
    for product in products:
        db_session.add(product)
    
    db_session.commit()
    
    # Return the created data for use in tests
    return {
        "users": users,
        "products": products
    }

class TestCartOperations:
    """Test cart operations"""
    
    def test_add_item_to_cart(self, client, test_data):
        """Test adding an item to cart"""
        user_id = test_data["users"][0].id
        product_id = test_data["products"][0].id
        
        response = client.post(
            "/api/v1/cart/add",
            json={
                "user_id": user_id,
                "product_id": product_id,
                "quantity": 2
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Item added to cart successfully"
        assert data["cart"]["cart_id"] is not None
        assert len(data["cart"]["items"]) == 1
        assert data["cart"]["items"][0]["product_id"] == product_id
        assert data["cart"]["items"][0]["quantity"] == 2
        assert data["cart"]["total_amount"] == 1999.98  # 2 * 999.99
    
    def test_view_cart(self, client, test_data):
        """Test viewing cart contents"""
        user_id = test_data["users"][0].id
        product_id = test_data["products"][0].id
        
        # First add an item to cart
        client.post(
            "/api/v1/cart/add",
            json={
                "user_id": user_id,
                "product_id": product_id,
                "quantity": 3
            }
        )
        
        # Then view the cart
        response = client.get(f"/api/v1/cart/{user_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Cart retrieved successfully"
        assert data["cart"]["cart_id"] is not None
        assert len(data["cart"]["items"]) == 1
        assert data["cart"]["items"][0]["quantity"] == 3
        assert abs(data["cart"]["total_amount"] - 2999.97) < 0.01  # 3 * 999.99
    
    def test_checkout_without_discount(self, client, test_data):
        """Test checkout without discount code"""
        user_id = test_data["users"][1].id
        product_id = test_data["products"][1].id
        
        # Add item to cart
        client.post(
            "/api/v1/cart/add",
            json={
                "user_id": user_id,
                "product_id": product_id,
                "quantity": 2
            }
        )
        
        # Checkout without discount
        response = client.post(
            "/api/v1/cart/checkout",
            json={
                "user_id": user_id
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Order created successfully"
        assert data["order"]["discount_applied"] == False
        assert data["order"]["discount_code"] is None
        assert data["order"]["total_amount"] == 59.98  # 2 * 29.99
        assert len(data["order"]["items"]) == 1
    
    def test_checkout_with_valid_discount_code(self, client, test_data):
        """Test checkout with a valid discount code"""
        user_id = test_data["users"][2].id
        product_id = test_data["products"][0].id
        
        # Generate a discount code via admin API
        admin_response = client.post(
            "/api/v1/admin/discount-code/generate?nth_order=1"
        )
        assert admin_response.status_code == 200
        discount_code = admin_response.json()["discount_code"]["code"]
        
        # Add item to cart
        client.post(
            "/api/v1/cart/add",
            json={
                "user_id": user_id,
                "product_id": product_id,
                "quantity": 1
            }
        )
        
        # Checkout with discount code
        response = client.post(
            "/api/v1/cart/checkout",
            json={
                "user_id": user_id,
                "discount_code": discount_code
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Order created successfully"
        assert data["order"]["discount_applied"] == True
        assert data["order"]["discount_code"] == discount_code
        # Original price: 999.99, Discount: 99.999, Final: 899.991
        assert abs(data["order"]["total_amount"] - 899.99) < 0.01
    
    def test_checkout_with_invalid_discount_code(self, client, test_data):
        """Test checkout with invalid discount code"""
        user_id = test_data["users"][0].id
        product_id = test_data["products"][0].id
        
        # Add item to cart
        client.post(
            "/api/v1/cart/add",
            json={
                "user_id": user_id,
                "product_id": product_id,
                "quantity": 1
            }
        )
        
        # Try to checkout with invalid discount code
        response = client.post(
            "/api/v1/cart/checkout",
            json={
                "user_id": user_id,
                "discount_code": "INVALID_CODE"
            }
        )
        
        assert response.status_code == 400
        data = response.json()
        assert "Invalid or already used discount code" in data["detail"]
    
    def test_discount_code_usage_once(self, client, test_data):
        """Test that discount codes can only be used once"""
        user1_id = test_data["users"][0].id
        user2_id = test_data["users"][1].id
        product_id = test_data["products"][0].id
        
        # Generate a discount code
        admin_response = client.post(
            "/api/v1/admin/discount-code/generate?nth_order=1"
        )
        assert admin_response.status_code == 200
        discount_code = admin_response.json()["discount_code"]["code"]
        
        # First user uses the code successfully
        client.post(
            "/api/v1/cart/add",
            json={
                "user_id": user1_id,
                "product_id": product_id,
                "quantity": 1
            }
        )
        
        response1 = client.post(
            "/api/v1/cart/checkout",
            json={
                "user_id": user1_id,
                "discount_code": discount_code
            }
        )
        assert response1.status_code == 200
        
        # Second user tries to use the same code
        client.post(
            "/api/v1/cart/add",
            json={
                "user_id": user2_id,
                "product_id": product_id,
                "quantity": 1
            }
        )
        
        response2 = client.post(
            "/api/v1/cart/checkout",
            json={
                "user_id": user2_id,
                "discount_code": discount_code
            }
        )
        
        assert response2.status_code == 400
        data = response2.json()
        assert "Invalid or already used discount code" in data["detail"]
    
    def test_admin_generate_code_every_nth_order(self, client, test_data):
        """Test admin discount code generation for every nth order"""
        # Create orders until we reach the nth order
        nth_order = 3
        user_ids = [user.id for user in test_data["users"]]
        product_id = test_data["products"][0].id
        
        # Create orders to reach the nth order
        for i in range(nth_order):
            user_id = user_ids[i % len(user_ids)]
            
            # Add item to cart
            client.post(
                "/api/v1/cart/add",
                json={
                    "user_id": user_id,
                    "product_id": product_id,
                    "quantity": 1
                }
            )
            
            # Checkout
            client.post(
                "/api/v1/cart/checkout",
                json={"user_id": user_id}
            )
        
        # Now try to generate discount code for every nth order
        response = client.post(
            f"/api/v1/admin/discount-code/generate?nth_order={nth_order}"
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Discount code generated successfully"
        assert "code" in data["discount_code"]
        assert data["discount_code"]["trigger_order_number"] == nth_order * 2  # Next eligible order
    
    def test_admin_summary(self, client, test_data):
        """Test admin summary endpoint"""
        user_id = test_data["users"][0].id
        product_id = test_data["products"][0].id
        
        # Create some orders first
        for i in range(2):
            client.post(
                "/api/v1/cart/add",
                json={
                    "user_id": user_id,
                    "product_id": product_id,
                    "quantity": 1
                }
            )
            
            client.post(
                "/api/v1/cart/checkout",
                json={"user_id": user_id}
            )
        
        # Generate a discount code
        client.post("/api/v1/admin/discount-code/generate?nth_order=2")
        
        # Get admin summary
        response = client.get("/api/v1/admin/summary")
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Admin summary retrieved successfully"
        
        summary = data["summary"]
        assert summary["total_orders"] >= 2
        assert summary["total_items_sold"] >= 2
        assert summary["total_revenue"] >= 1999.98  # 2 * 999.99
        assert "discount_codes" in summary
        assert "total_discount_given" in summary
        assert len(summary["discount_codes"]) >= 1
    
    def test_empty_cart_checkout(self, client, test_data):
        """Test checkout with empty cart"""
        user_id = test_data["users"][0].id
        
        response = client.post(
            "/api/v1/cart/checkout",
            json={"user_id": user_id}
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "No active cart found" in data["detail"]
    
    def test_add_item_to_nonexistent_product(self, client, test_data):
        """Test adding non-existent product to cart"""
        user_id = test_data["users"][0].id
        
        response = client.post(
            "/api/v1/cart/add",
            json={
                "user_id": user_id,
                "product_id": 999,  # Non-existent product
                "quantity": 1
            }
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "Product not found" in data["detail"]
    
    def test_admin_generate_code_not_eligible(self, client, test_data):
        """Test admin discount code generation when not eligible"""
        # First create some orders but not enough to reach the nth milestone
        user_id = test_data["users"][0].id
        product_id = test_data["products"][0].id
        
        # Create 3 orders (not enough for nth=5)
        for i in range(3):
            client.post(
                "/api/v1/cart/add",
                json={
                    "user_id": user_id,
                    "product_id": product_id,
                    "quantity": 1
                }
            )
            
            client.post(
                "/api/v1/cart/checkout",
                json={"user_id": user_id}
            )
        
        # Now try to generate discount code for every 5th order (should fail)
        response = client.post(
            "/api/v1/admin/discount-code/generate?nth_order=5"
        )
        
        assert response.status_code == 400
        data = response.json()
        assert "Not eligible to generate discount code yet" in data["detail"] 
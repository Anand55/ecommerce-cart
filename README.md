# 🛒 Ecommerce Store Backend

A robust, scalable ecommerce backend built with FastAPI, SQLAlchemy, and SQLite. This project implements a fully functional ecommerce system where:

- **Users** can add items to their cart and place orders
- **Automatic discount generation** occurs every nth order (10% discount codes)
- **One-time-use discount codes** apply to entire orders
- **Admin APIs** allow generating discount codes and viewing purchase summaries
- **Comprehensive testing** ensures reliability and data integrity

## 📐 Architecture

### Layered Structure

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Application                      │
├─────────────────────────────────────────────────────────────┤
│  Routers Layer (API Endpoints)                             │
│  ├── /cart/* (Cart operations)                             │
│  ├── /admin/* (Admin operations)                           │
│  └── /order/* (Order management)                           │
├─────────────────────────────────────────────────────────────┤
│  Service/CRUD Layer (Business Logic)                       │
│  ├── cart_crud.py (Cart operations)                        │
│  ├── order_crud.py (Order processing)                      │
│  └── admin_crud.py (Admin functions)                       │
├─────────────────────────────────────────────────────────────┤
│  Data Layer (Persistence)                                   │
│  ├── models.py (SQLAlchemy entities)                       │
│  ├── schemas.py (Pydantic validation)                      │
│  └── db.py (Database connection)                           │
├─────────────────────────────────────────────────────────────┤
│  Database Layer (SQLite/PostgreSQL)                        │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Cart Operations**: `POST /cart/add` → Create/get active cart → Add product
2. **Checkout Process**: `POST /cart/checkout` → Validate cart + optional discount → Create Order
3. **Discount Generation**: `POST /admin/discount-code/generate` → Every nth order triggers code
4. **Admin Analytics**: `GET /admin/summary` → Aggregated order, item, discount stats

## 🔧 Tech Stack

| Component | Technology | Version | Purpose |
|-----------|------------|---------|---------|
| **Backend Framework** | FastAPI | ≥0.104.0 | High-performance async API framework |
| **Language** | Python | 3.11+ | Modern Python with type hints |
| **ORM** | SQLAlchemy | ≥2.0.0 | Database abstraction and query building |
| **Database** | SQLite | In-memory | Development/testing database |
| **Validation** | Pydantic | ≥2.0.0 | Request/response validation |
| **Testing** | Pytest | ≥8.0.0 | Unit and integration testing |
| **HTTP Client** | httpx | ≥0.28.0 | FastAPI TestClient dependency |
| **Server** | Uvicorn | ≥0.24.0 | ASGI server for production |

## 🗃️ Database Schema

### Core Entities

```sql
-- Users table
User (
    id: Integer (Primary Key)
    email: String (Unique, Not Null)
    created_at: DateTime (Default: now())
)

-- Products catalog
Product (
    id: Integer (Primary Key)
    name: String (Not Null)
    price: Float (Not Null)
    created_at: DateTime (Default: now())
)

-- Shopping carts
Cart (
    id: Integer (Primary Key)
    user_id: Integer (Foreign Key → User.id)
    is_checked_out: Boolean (Default: false)
    created_at: DateTime (Default: now())
)

-- Cart items
CartItem (
    id: Integer (Primary Key)
    cart_id: Integer (Foreign Key → Cart.id)
    product_id: Integer (Foreign Key → Product.id)
    quantity: Integer (Not Null)
    UNIQUE(cart_id, product_id)
)

-- Orders
Order (
    id: Integer (Primary Key)
    user_id: Integer (Foreign Key → User.id)
    cart_id: Integer (Foreign Key → Cart.id)
    total_amount: Float (Not Null)
    discount_applied: Boolean (Default: false)
    discount_code_id: Integer (Foreign Key → DiscountCode.id, Nullable)
    created_at: DateTime (Default: now())
)

-- Order items (price snapshots)
OrderItem (
    id: Integer (Primary Key)
    order_id: Integer (Foreign Key → Order.id)
    product_name: String (Not Null)
    quantity: Integer (Not Null)
    price_at_purchase: Float (Not Null)
)

-- Discount codes
DiscountCode (
    id: Integer (Primary Key)
    code: String (Unique, Not Null)
    created_at: DateTime (Default: now())
    used: Boolean (Default: false)
    trigger_order_number: Integer (Not Null)
    used_by_order_id: Integer (Foreign Key → Order.id, Nullable)
)
```

## 🚀 API Endpoints

### 🛒 Cart APIs

#### `POST /api/v1/cart/add`
Add products to a user's shopping cart.

**Request Body:**
```json
{
    "user_id": 1,
    "product_id": 2,
    "quantity": 3
}
```

**Response:**
```json
{
    "message": "Item added to cart successfully",
    "cart": {
        "cart_id": 1,
        "items": [
            {
                "product_id": 2,
                "quantity": 3,
                "product_name": "Laptop",
                "price": 999.99
            }
        ],
        "total_amount": 2999.97
    }
}
```

#### `GET /api/v1/cart/{user_id}`
Retrieve the current active cart for a user.

**Response:**
```json
{
    "message": "Cart retrieved successfully",
    "cart": {
        "cart_id": 1,
        "items": [...],
        "total_amount": 2999.97
    }
}
```

#### `POST /api/v1/cart/checkout`
Complete the checkout process with optional discount code.

**Request Body:**
```json
{
    "user_id": 1,
    "discount_code": "SAVE10-ABC123"
}
```

**Response:**
```json
{
    "message": "Order created successfully",
    "order": {
        "order_id": 1,
        "total_amount": 899.99,
        "discount_applied": true,
        "discount_code": "SAVE10-ABC123",
        "items": [
            {
                "product_name": "Laptop",
                "quantity": 1,
                "price_at_purchase": 999.99
            }
        ],
        "item_count": 1
    }
}
```

### 🛠 Admin APIs

#### `POST /api/v1/admin/discount-code/generate?nth_order=5`
Generate a new discount code when total orders reach nth milestone.

**Response:**
```json
{
    "message": "Discount code generated successfully",
    "discount_code": {
        "code": "SAVE10-XYZ789",
        "trigger_order_number": 10,
        "created_at": "2024-01-15T10:30:00"
    }
}
```

#### `GET /api/v1/admin/summary`
Get comprehensive business analytics.

**Response:**
```json
{
    "message": "Admin summary retrieved successfully",
    "summary": {
        "total_orders": 15,
        "total_items_sold": 45,
        "total_revenue": 12500.50,
        "discount_codes": [
            {
                "code": "SAVE10-ABC123",
                "used": true,
                "trigger_order_number": 5
            }
        ],
        "total_discount_given": 1250.05
    }
}
```

## 🧪 Test Cases

### ✅ Core Functionality Tests
- **Cart Operations**: Add items, view cart, quantity management
- **Checkout Process**: Normal checkout, discount application, total calculation
- **Discount Logic**: Code generation, validation, one-time usage
- **Admin Functions**: Code generation, summary statistics

### ✅ Edge Case Tests
- **Error Handling**: Invalid products, empty carts, reused codes
- **Validation**: Non-existent users, invalid discount codes
- **Business Rules**: Discount eligibility, order milestones

### ✅ Integration Tests
- **End-to-End**: Complete purchase flow with discounts
- **Database Integrity**: Foreign key relationships, constraints
- **API Responses**: Status codes, JSON structure, error messages

### Running Tests
```bash
# Run all tests
python -m pytest

# Run with verbose output
python -m pytest -v

# Run specific test file
python -m pytest tests/test_cart_checkout.py -v

# Run with coverage
python -m pytest --cov=app
```

## 📁 Project Structure

```
ecommerce-cart/
├── 📁 app/                          # Main application package
│   ├── __init__.py
│   ├── main.py                      # FastAPI app entry point
│   ├── db.py                        # Database configuration
│   ├── models.py                    # SQLAlchemy models
│   ├── schemas.py                   # Pydantic schemas
│   ├── 📁 crud/                     # Business logic layer
│   │   ├── __init__.py
│   │   ├── cart.py                  # Cart operations
│   │   ├── order.py                 # Order processing
│   │   └── admin.py                 # Admin functions
│   ├── 📁 routers/                  # API endpoints
│   │   ├── __init__.py
│   │   ├── cart.py                  # Cart API routes
│   │   ├── order.py                 # Order API routes
│   │   └── admin.py                 # Admin API routes
│   └── utils.py                     # Common utilities
├── 📁 tests/                        # Test suite
│   ├── __init__.py
│   └── test_cart_checkout.py        # Comprehensive test cases
├── 📄 requirements.txt              # Python dependencies
├── 📄 pytest.ini                   # Pytest configuration
├── 📄 run.py                       # Application runner
├── 📄 create_test_data.py          # Database seeding script
└── 📄 README.md                    # This file
```

## 🏗️ System Design Decisions

### 1. **Database Choice: SQLite → PostgreSQL**
- **Development**: SQLite in-memory for fast iteration
- **Production**: PostgreSQL for scalability and ACID compliance
- **Migration**: Simple engine configuration change

### 2. **Discount Code Strategy**
- **Generation**: Every nth order triggers automatic code creation
- **Usage**: One-time-use with 10% discount on entire order
- **Validation**: Latest generated code only, prevents reuse

### 3. **Cart Management**
- **Active Carts**: One active cart per user, auto-creation
- **Item Handling**: Increment quantity for existing items
- **Checkout**: Cart becomes inactive, items snapshot to order

### 4. **Price Snapshotting**
- **OrderItems**: Store product name and price at purchase time
- **Benefits**: Historical accuracy, price change immunity
- **Trade-offs**: Slightly larger storage, better data integrity

### 5. **Transaction Safety**
- **Checkout Process**: Database transactions ensure atomicity
- **Discount Application**: Concurrent-safe code usage
- **Error Handling**: Rollback on validation failures

### 6. **API Design Principles**
- **RESTful**: Clear resource-based endpoints
- **Validation**: Pydantic schemas for request/response
- **Error Handling**: Consistent HTTP status codes
- **Documentation**: Auto-generated OpenAPI/Swagger docs

## 🚀 Getting Started

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd ecommerce-cart
```

2. **Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Initialize database**
```bash
python create_test_data.py
```

5. **Run the application**
```bash
python run.py
# Or directly with uvicorn
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Environment Variables
```bash
# Database configuration
DATABASE_URL=sqlite:///./ecommerce_cart.db

# For production (PostgreSQL)
DATABASE_URL=postgresql://user:password@localhost/ecommerce_db
```

## 📚 API Documentation

### Interactive Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Postman Collection
```json
{
    "info": {
        "name": "Ecommerce Cart API",
        "description": "Complete API collection for ecommerce backend"
    },
    "item": [
        {
            "name": "Cart Operations",
            "item": [
                {
                    "name": "Add to Cart",
                    "request": {
                        "method": "POST",
                        "url": "{{base_url}}/api/v1/cart/add",
                        "body": {
                            "mode": "raw",
                            "raw": "{\"user_id\": 1, \"product_id\": 1, \"quantity\": 2}",
                            "options": {"raw": {"language": "json"}}
                        }
                    }
                },
                {
                    "name": "View Cart",
                    "request": {
                        "method": "GET",
                        "url": "{{base_url}}/api/v1/cart/1"
                    }
                },
                {
                    "name": "Checkout",
                    "request": {
                        "method": "POST",
                        "url": "{{base_url}}/api/v1/cart/checkout",
                        "body": {
                            "mode": "raw",
                            "raw": "{\"user_id\": 1, \"discount_code\": \"SAVE10-ABC123\"}",
                            "options": {"raw": {"language": "json"}}
                        }
                    }
                }
            ]
        },
        {
            "name": "Admin Operations",
            "item": [
                {
                    "name": "Generate Discount Code",
                    "request": {
                        "method": "POST",
                        "url": "{{base_url}}/api/v1/admin/discount-code/generate?nth_order=5"
                    }
                },
                {
                    "name": "Get Admin Summary",
                    "request": {
                        "method": "GET",
                        "url": "{{base_url}}/api/v1/admin/summary"
                    }
                }
            ]
        }
    ],
    "variable": [
        {
            "key": "base_url",
            "value": "http://localhost:8000"
        }
    ]
}
```

## 🔍 Monitoring & Logging

### Health Check
```bash
curl http://localhost:8000/health
# Response: {"status": "ok"}
```

### Application Metrics
- **Order Volume**: Track total orders and revenue
- **Discount Usage**: Monitor code generation and application rates
- **Performance**: Response times and error rates
- **Database**: Query performance and connection health

## 🚀 Deployment

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Production Considerations
- **Database**: Use PostgreSQL with connection pooling
- **Caching**: Redis for session management and caching
- **Load Balancing**: Nginx reverse proxy
- **Monitoring**: Prometheus + Grafana
- **Logging**: Structured logging with ELK stack

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 style guidelines
- Write comprehensive tests for new features
- Update documentation for API changes
- Use type hints throughout the codebase

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the test cases for usage examples

---

**Built with ❤️ using FastAPI, SQLAlchemy, and modern Python practices.** 
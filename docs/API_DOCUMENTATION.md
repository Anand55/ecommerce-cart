# 🛒 Ecommerce API Documentation for Lovable

## 🌐 **Public API Base URL**
```
https://83a95d48324a.ngrok-free.app
```

## 📋 **API Overview**

This is a complete ecommerce backend API with the following features:
- **User Management**: Create and retrieve users
- **Cart Operations**: Add items, view cart, checkout
- **Order Processing**: Complete purchase flow with discounts
- **Admin Functions**: Generate discount codes, view analytics

---

## 🔐 **Authentication**
Currently, the API uses simple user ID-based operations. No authentication tokens required.

---

## 📚 **API Endpoints**

### 🏥 **Health Check**
```http
GET /health
```
**Response:**
```json
{
    "status": "ok"
}
```

---

### 👤 **User Management**

#### **Create User**
```http
POST /api/v1/users/create
```
**Request Body:**
```json
{
    "email": "user@example.com"
}
```
**Response:**
```json
{
    "id": 1,
    "email": "user@example.com",
    "created_at": "2024-01-15T10:30:00"
}
```
**Notes:** Idempotent - same email returns existing user

#### **Get User by ID**
```http
GET /api/v1/users/{user_id}
```
**Response:**
```json
{
    "id": 1,
    "email": "user@example.com",
    "created_at": "2024-01-15T10:30:00"
}
```

#### **List All Users**
```http
GET /api/v1/users/
```
**Response:**
```json
[
    {
        "id": 1,
        "email": "user1@example.com",
        "created_at": "2024-01-15T10:30:00"
    },
    {
        "id": 2,
        "email": "user2@example.com",
        "created_at": "2024-01-15T11:45:00"
    }
]
```

---

### 🛒 **Cart Operations**

#### **Add Item to Cart**
```http
POST /api/v1/cart/add
```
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

#### **View User's Cart**
```http
GET /api/v1/cart/{user_id}
```
**Response:**
```json
{
    "message": "Cart retrieved successfully",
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

#### **Checkout Cart**
```http
POST /api/v1/cart/checkout
```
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

---

### 🛠 **Admin Operations**

#### **Generate Discount Code**
```http
POST /api/v1/admin/discount-code/generate?nth_order=5
```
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

#### **Get Admin Summary**
```http
GET /api/v1/admin/summary
```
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

---

## 📊 **Available Test Data**

### **Users**
- ID: 1, Email: user1@example.com
- ID: 2, Email: user2@example.com  
- ID: 3, Email: user3@example.com
- ID: 4, Email: testuser1@example.com
- ID: 5, Email: testuser2@example.com

### **Products**
- ID: 1, Name: Laptop, Price: $999.99
- ID: 2, Name: Mouse, Price: $29.99
- ID: 3, Name: Keyboard, Price: $79.99
- ID: 4, Name: Monitor, Price: $299.99

### **Discount Codes**
- SAVE10 (unused)
- WELCOME20 (unused)
- LOYALTY15 (unused)
- SAVE10-DD5Y7Q (unused)
- SAVE10-TGINNF (unused)
- SAVE10-4QUSM5 (unused)
- SAVE10-0OBNAJ (unused)

---

## 🔄 **Complete Ecommerce Flow**

### **1. User Registration**
```bash
curl -X POST "https://83a95d48324a.ngrok-free.app/api/v1/users/create" \
     -H "Content-Type: application/json" \
     -d '{"email": "newuser@example.com"}'
```

### **2. Add Items to Cart**
```bash
curl -X POST "https://83a95d48324a.ngrok-free.app/api/v1/cart/add" \
     -H "Content-Type: application/json" \
     -d '{"user_id": 1, "product_id": 1, "quantity": 2}'
```

### **3. View Cart**
```bash
curl -X GET "https://83a95d48324a.ngrok-free.app/api/v1/cart/1"
```

### **4. Checkout with Discount**
```bash
curl -X POST "https://83a95d48324a.ngrok-free.app/api/v1/cart/checkout" \
     -H "Content-Type: application/json" \
     -d '{"user_id": 1, "discount_code": "SAVE10"}'
```

---

## 🎯 **UI Implementation Suggestions**

### **User Interface Components**

1. **User Registration/Login**
   - Email input field
   - Create user button
   - Display user ID after creation

2. **Product Catalog**
   - Display available products (hardcoded for now)
   - Add to cart buttons
   - Quantity selectors

3. **Shopping Cart**
   - Cart items list
   - Quantity adjustments
   - Total calculation
   - Checkout button

4. **Checkout Process**
   - Order summary
   - Discount code input
   - Final total with discount
   - Place order button

5. **Admin Dashboard**
   - Generate discount codes
   - View sales analytics
   - Monitor discount usage

### **State Management**

- **User State**: Store user ID after registration
- **Cart State**: Track cart items and totals
- **Order State**: Store order history
- **Discount State**: Track available discount codes

### **Error Handling**

- **404 Errors**: User not found, product not found
- **400 Errors**: Invalid discount codes, empty cart
- **Validation**: Email format, quantity limits

---

## 🧪 **Testing the API**

### **Quick Test Commands**

```bash
# Health check
curl https://83a95d48324a.ngrok-free.app/health

# Create user
curl -X POST "https://83a95d48324a.ngrok-free.app/api/v1/users/create" \
     -H "Content-Type: application/json" \
     -d '{"email": "test@example.com"}'

# List users
curl https://83a95d48324a.ngrok-free.app/api/v1/users/

# Add to cart
curl -X POST "https://83a95d48324a.ngrok-free.app/api/v1/cart/add" \
     -H "Content-Type: application/json" \
     -d '{"user_id": 1, "product_id": 1, "quantity": 1}'

# View cart
curl https://83a95d48324a.ngrok-free.app/api/v1/cart/1

# Checkout
curl -X POST "https://83a95d48324a.ngrok-free.app/api/v1/cart/checkout" \
     -H "Content-Type: application/json" \
     -d '{"user_id": 1}'

# Admin summary
curl https://83a95d48324a.ngrok-free.app/api/v1/admin/summary
```

---

## 📝 **Notes for Development**

1. **CORS**: The API supports cross-origin requests
2. **Rate Limiting**: No rate limiting implemented
3. **Data Persistence**: SQLite database (data persists between requests)
4. **Discount Codes**: One-time use, 10% discount on entire order
5. **Idempotency**: User creation is idempotent (same email = same user)

---

## 🚀 **Ready for UI Development**

The API is fully functional and ready for Lovable to build the ecommerce UI. All endpoints are tested and working through the public ngrok URL.

**Base URL**: `https://83a95d48324a.ngrok-free.app`

**API Documentation**: Available at `https://83a95d48324a.ngrok-free.app/docs` (Swagger UI) 
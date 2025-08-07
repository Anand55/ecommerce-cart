import hashlib
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional

def generate_unique_id() -> str:
    """Generate a unique identifier"""
    return str(uuid.uuid4())

def hash_password(password: str) -> str:
    """Hash a password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def format_datetime(dt: datetime) -> str:
    """Format datetime to ISO string"""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.isoformat()

def parse_datetime(dt_str: str) -> datetime:
    """Parse ISO datetime string"""
    return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))

def validate_email(email: str) -> bool:
    """Basic email validation"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def calculate_total_price(items: list) -> float:
    """Calculate total price from list of items"""
    # TODO: Implement price calculation logic
    return sum(item.get('price', 0) * item.get('quantity', 0) for item in items)

def format_currency(amount: float) -> str:
    """Format amount as currency string"""
    return f"${amount:.2f}"

def sanitize_input(text: str) -> str:
    """Basic input sanitization"""
    import html
    return html.escape(text.strip())

def create_response(data: Any = None, message: str = "", status: str = "success") -> Dict[str, Any]:
    """Create standardized API response"""
    response = {
        "status": status,
        "message": message,
        "timestamp": format_datetime(datetime.now())
    }
    if data is not None:
        response["data"] = data
    return response

def paginate_results(items: list, page: int = 1, page_size: int = 10) -> Dict[str, Any]:
    """Paginate a list of items"""
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    
    total_items = len(items)
    total_pages = (total_items + page_size - 1) // page_size
    
    return {
        "items": items[start_idx:end_idx],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": total_items,
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_prev": page > 1
        }
    } 
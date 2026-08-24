import re
import json
from pathlib import Path
from typing import Optional, Dict, Any

# Load orders once at module import
ORDERS_PATH = Path(__file__).parent.parent.parent / "data" / "orders.json"
with open(ORDERS_PATH, "r") as f:
    ORDERS_DATA = json.load(f)
    ORDERS = {o["order_id"]: o for o in ORDERS_DATA["orders"]}

# Fields that are safe to expose to customers (per data dictionary)
SAFE_FIELDS = {
    "order_id", "membership_tier", "items", "placed_at", "status",
    "status_updated_at", "shipped_at", "delivered_at", "carrier",
    "tracking_number", "estimated_delivery", "customer_safe_message"
}

def normalize_order_id(order_id: str) -> str:
    """Strip whitespace, convert to uppercase."""
    return order_id.strip().upper()

def validate_order_id(order_id: str) -> bool:
    """Check if order_id matches the expected pattern."""
    pattern = r"^ORD-\d{4}$"
    return bool(re.match(pattern, order_id))

def lookup_order(order_id: str) -> Optional[Dict[str, Any]]:
    """Return the full order dict if found, else None."""
    norm = normalize_order_id(order_id)
    return ORDERS.get(norm)

def sanitize_order_result(order: Dict[str, Any]) -> Dict[str, Any]:
    """
    Return only customer-safe fields from the order.
    Also override stale delivery fields for cancelled/returned orders.
    """
    safe = {}
    for key, value in order.items():
        if key in SAFE_FIELDS:
            safe[key] = value
    
    # Override stale fields if status is cancelled or returned
    status = safe.get("status")
    if status in ("cancelled", "returned"):
        safe.pop("estimated_delivery", None)
        safe.pop("carrier", None)
        safe.pop("tracking_number", None)
        safe.pop("shipped_at", None)
        safe.pop("delivered_at", None)
    
    return safe
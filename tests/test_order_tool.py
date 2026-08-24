import pytest
from src.tools.order_tool import (
    normalize_order_id,
    validate_order_id,
    lookup_order,
    sanitize_order_result
)

def test_normalize_order_id():
    assert normalize_order_id(" ord-1007 ") == "ORD-1007"
    assert normalize_order_id("ORD-1007") == "ORD-1007"
    assert normalize_order_id("ord-1007") == "ORD-1007"
    assert normalize_order_id("  ORD-1007  ") == "ORD-1007"

def test_validate_order_id():
    assert validate_order_id("ORD-1007") is True
    assert validate_order_id("ORD-1007") is True  # already uppercase
    assert validate_order_id("ord-1007") is True  # pattern allows uppercase, but normalize handles
    # The pattern is case-sensitive, but we call validate after normalize, so it's fine.
    # Actually we should test with normalized values.
    assert validate_order_id(normalize_order_id("ord-1007")) is True
    assert validate_order_id("ORD-1007") is True
    assert validate_order_id("ORD-100") is False
    assert validate_order_id("ORD-10007") is False
    assert validate_order_id("1007") is False
    assert validate_order_id("") is False

def test_lookup_order():
    order = lookup_order("ORD-1001")
    assert order is not None
    assert order["order_id"] == "ORD-1001"
    assert order["status"] == "pending"
    assert lookup_order("ORD-9999") is None
    assert lookup_order("ord-1001") is not None  # normalize works

def test_sanitize_order_result():
    order = lookup_order("ORD-1004")  # cancelled order with stale fields
    safe = sanitize_order_result(order)
    # Should have customer-safe fields, no customer or internal
    assert "customer" not in safe
    assert "internal" not in safe
    # Should have status and other safe fields
    assert safe["order_id"] == "ORD-1004"
    assert safe["status"] == "cancelled"
    # Stale fields should be removed
    assert "estimated_delivery" not in safe
    assert "carrier" not in safe
    assert "tracking_number" not in safe
    # For a shipped order, fields should remain
    order2 = lookup_order("ORD-1003")
    safe2 = sanitize_order_result(order2)
    assert safe2["status"] == "shipped"
    assert "carrier" in safe2
    assert "tracking_number" in safe2
    assert "estimated_delivery" in safe2
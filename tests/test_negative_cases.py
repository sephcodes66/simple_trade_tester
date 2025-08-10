import pytest
from system_under_test.trading_system import MockTradingSystem

@pytest.fixture
def trading_system():
    """Provides a clean instance of the trading system for each test."""
    return MockTradingSystem()

# It's just as important to test what should *not* work.
# These are some common invalid order scenarios.
@pytest.mark.parametrize("bad_order, expected_error_msg", [
    # Test cases for various invalid order submissions
    ({}, "Invalid order: missing one or more required fields."),
    ({"product": "MSFT", "side": "BUY", "quantity": 10}, "Invalid order: missing one or more required fields."),
    ({"product": "UNKNOWN", "type": "LIMIT", "side": "BUY", "price": 150.0, "quantity": 10}, "Unknown product."),
    ({"product": "MSFT", "type": "LIMIT", "side": "BUY", "quantity": 10}, "Price is required for this order type."),
    ({"product": "MSFT", "type": "LIMIT", "side": "BUY", "price": 150.0, "quantity": -1}, "Quantity must be a positive number."),
    ({"product": "MSFT", "type": "LIMIT", "side": "BUY", "price": 150.0, "quantity": 0}, "Quantity must be a positive number."),
])
def test_submit_invalid_order(trading_system, bad_order, expected_error_msg):
    """
    The system should gracefully reject orders that are malformed or invalid.
    """
    order_id, message = trading_system.submit_order(bad_order)
    
    # No order ID should be returned for a failed submission
    assert order_id is None
    # The error message should be what we expect
    assert message == expected_error_msg
    # The order book should remain empty
    assert len(trading_system.get_order_book()) == 0

def test_cancel_non_existent_order(trading_system):
    """
    Trying to cancel an order that doesn't exist should fail cleanly.
    """
    success, message = trading_system.cancel_order(order_id=12345) # Some random, non-existent ID
    assert not success
    assert message == "Order ID not found."

def test_cancel_already_filled_order(trading_system):
    """
    Once an order is filled, you shouldn't be able to cancel it.
    """
    # Set up a scenario where a trade occurs immediately
    buy_order = {"product": "MSFT", "type": "LIMIT", "side": "BUY", "price": 300.0, "quantity": 10}
    sell_order = {"product": "MSFT", "type": "LIMIT", "side": "SELL", "price": 300.0, "quantity": 10}
    
    buy_order_id, _ = trading_system.submit_order(buy_order)
    trading_system.submit_order(sell_order) # This should trigger a trade
    
    # Now, try to cancel the buy order, which should be filled
    success, message = trading_system.cancel_order(buy_order_id)
    assert not success
    assert message == "Cannot cancel an order that is not open."

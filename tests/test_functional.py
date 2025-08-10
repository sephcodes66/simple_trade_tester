import pytest
from system_under_test.trading_system import MockTradingSystem

# Fixture to provide a clean trading system for each test
@pytest.fixture
def trading_system():
    """Provides a fresh, clean instance of the trading system for each test."""
    return MockTradingSystem()

# Let's test a few different types of valid orders using parametrize
# This is a good way to avoid writing repetitive test code
@pytest.mark.parametrize("order", [
    ({"product": "MSFT", "type": "LIMIT", "side": "BUY", "price": 299.0, "quantity": 15}),
    ({"product": "NVDA", "type": "MARKET", "side": "SELL", "quantity": 8}),
    ({"product": "MSFT_OPT_C310_251231", "type": "LIMIT", "side": "BUY", "price": 12.5, "quantity": 3}),
])
def test_submit_valid_orders(trading_system, order):
    """
    Checks if the system correctly accepts different types of valid orders.
    """
    order_id, message = trading_system.submit_order(order)
    assert order_id is not None, "The system should have assigned an order ID."
    assert message == "Order accepted."
    
    # Make sure the order is actually in the order book
    assert len(trading_system.get_order_book()) > 0

def test_cancel_open_order(trading_system):
    """
    You should be able to cancel an order that hasn't been filled yet.
    """
    # First, place an order that won't be immediately matched
    order_to_cancel = {"product": "MSFT", "type": "LIMIT", "side": "BUY", "price": 290.0, "quantity": 10}
    order_id, _ = trading_system.submit_order(order_to_cancel)
    
    # Now, try to cancel it
    success, message = trading_system.cancel_order(order_id)
    assert success, "Canceling an open order should be successful."
    assert message == "Order successfully canceled."
    
    # The order should not be in the active order book anymore
    active_order_ids = [o['id'] for o in trading_system.get_order_book()]
    assert order_id not in active_order_ids

def test_simple_trade_execution(trading_system):
    """
    A simple test to ensure a trade happens when a buy and sell order match.
    """
    buy_order = {"product": "NVDA", "type": "LIMIT", "side": "BUY", "price": 800.0, "quantity": 5}
    sell_order = {"product": "NVDA", "type": "LIMIT", "side": "SELL", "price": 800.0, "quantity": 5}
    
    trading_system.submit_order(buy_order)
    trading_system.submit_order(sell_order)
    
    # We should have exactly one trade in the history
    assert len(trading_system.get_trade_history()) == 1
    
    trade = trading_system.get_trade_history()[0]
    assert trade['product'] == "NVDA"
    assert trade['price'] == 800.0
    assert trade['quantity'] == 5

def test_derivative_trade(trading_system):
    """
    Make sure we can trade derivatives (options in this case) too.
    """
    buy_order = {"product": "MSFT_OPT_C310_251231", "type": "LIMIT", "side": "BUY", "price": 12.0, "quantity": 2}
    sell_order = {"product": "MSFT_OPT_C310_251231", "type": "LIMIT", "side": "SELL", "price": 11.9, "quantity": 2}

    trading_system.submit_order(buy_order)
    trading_system.submit_order(sell_order)

    assert len(trading_system.get_trade_history()) == 1
    trade = trading_system.get_trade_history()[0]
    assert trade['product'] == "MSFT_OPT_C310_251231"
    assert trade['price'] == 11.9
    assert trade['quantity'] == 2

import pytest
import os
import csv
import datetime
from system_under_test.trading_system import MockTradingSystem

@pytest.fixture
def system_with_trades():
    """
    Sets up the trading system with a few trades already executed.
    This way, we have some data to generate a report from.
    """
    system = MockTradingSystem()
    
    # Let's create some trades
    system.submit_order({"product": "MSFT", "type": "LIMIT", "side": "BUY", "price": 300.0, "quantity": 10})
    system.submit_order({"product": "MSFT", "type": "LIMIT", "side": "SELL", "price": 299.0, "quantity": 5})
    system.submit_order({"product": "NVDA", "type": "LIMIT", "side": "BUY", "price": 800.0, "quantity": 2})
    system.submit_order({"product": "NVDA", "type": "LIMIT", "side": "SELL", "price": 800.0, "quantity": 2})
    
    return system

def test_report_file_is_created(system_with_trades):
    """
    First, let's just make sure the report file is actually created.
    """
    today = datetime.date.today()
    report_filename = system_with_trades.generate_regulatory_report(today)
    assert os.path.exists(report_filename), "The report file should exist after generation."

def test_report_data_is_accurate(system_with_trades):
    """
    This is the important one: is the data in the report correct?
    """
    today = datetime.date.today()
    report_filename = system_with_trades.generate_regulatory_report(today)
        
    # Now, let's read the CSV and check its contents
    with open(report_filename, 'r') as csvfile:
        reader = csv.DictReader(csvfile)
        rows = list(reader)
        
        # 1. Check the headers
        expected_headers = ['trade_id', 'timestamp', 'product', 'quantity', 'price']
        assert reader.fieldnames == expected_headers, "The CSV headers are not correct."
        
        # 2. Check if the number of trades matches
        system_trades = system_with_trades.get_trade_history()
        assert len(rows) == len(system_trades), "The number of trades in the report should match the system."
        
        # 3. Spot-check a trade for data integrity
        # Let's find the MSFT trade in the report
        msft_report_trade = next((row for row in rows if row['product'] == 'MSFT'), None)
        assert msft_report_trade is not None, "Could not find the MSFT trade in the report."
        
        # And find the same trade in the system's history
        msft_system_trade = next((t for t in system_trades if t['product'] == 'MSFT'), None)
        
        # Compare the values (after casting from string)
        assert int(msft_report_trade['trade_id']) == msft_system_trade['trade_id']
        assert int(msft_report_trade['quantity']) == msft_system_trade['quantity']
        assert float(msft_report_trade['price']) == msft_system_trade['price']

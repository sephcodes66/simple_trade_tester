import pytest
import time
import json
from system_under_test.trading_system import MockTradingSystem

# These tests can be a bit slow, so it's good practice to mark them.
# In a real CI/CD pipeline, you might run these less frequently.
@pytest.mark.performance
class TestPerformance:

    @pytest.fixture
    def trading_system(self):
        """Provides a clean instance of the trading system for each test."""
        return MockTradingSystem()

    def test_order_ingestion_speed(self, trading_system):
        """
        Let's see how fast the system can take in new orders.
        """
        order_count = 1000
        orders_to_submit = [
            {"product": "MSFT", "type": "LIMIT", "side": "BUY", "price": 300.0 + (i * 0.01), "quantity": 10}
            for i in range(order_count)
        ]
        
        start_time = time.time()
        
        for order in orders_to_submit:
            trading_system.submit_order(order)
            
        end_time = time.time()
        duration = end_time - start_time
        
        throughput = order_count / duration
        avg_latency_ms = (duration / order_count) * 1000
        
        print(f"\n--- Order Ingestion Performance ---")
        print(f"Processed {order_count} orders in {duration:.2f} seconds.")
        print(f"  -> Throughput: {throughput:.0f} orders/sec")
        print(f"  -> Average Latency: {avg_latency_ms:.4f} ms/order")
        
        # Save results for visualization
        with open("performance_results.json", "w") as f:
            json.dump({"order_ingestion_throughput": throughput}, f)

        assert throughput > 500

    def test_trade_matching_speed(self, trading_system):
        """
        Now, let's test how quickly the system can match and execute trades.
        """
        trade_count = 500
        # Create a bunch of orders that will definitely match
        buy_orders = [
            {"product": "NVDA", "type": "LIMIT", "side": "BUY", "price": 800.0, "quantity": 1}
            for _ in range(trade_count)
        ]
        sell_orders = [
            {"product": "NVDA", "type": "LIMIT", "side": "SELL", "price": 800.0, "quantity": 1}
            for _ in range(trade_count)
        ]
        
        # Load up the sell orders first
        for order in sell_orders:
            trading_system.submit_order(order)
            
        start_time = time.time()
        
        # Now, submit the buy orders to trigger the trades
        for order in buy_orders:
            trading_system.submit_order(order)
            
        end_time = time.time()
        duration = end_time - start_time
        
        throughput = trade_count / duration
        
        print(f"\n--- Trade Execution Performance ---")
        print(f"Executed {trade_count} trades in {duration:.2f} seconds.")
        print(f"  -> Throughput: {throughput:.0f} trades/sec")
        
        # Append results to the same file
        with open("performance_results.json", "r+") as f:
            data = json.load(f)
            data["trade_execution_throughput"] = throughput
            f.seek(0)
            json.dump(data, f)

        assert trading_system.get_trade_history() is not None
        assert len(trading_system.get_trade_history()) == trade_count
        assert throughput > 250
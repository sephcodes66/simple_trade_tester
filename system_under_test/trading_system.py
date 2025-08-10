import datetime
import csv

# A mock trading system for testing purposes.
# It's not meant to be a full-featured, production-ready system.
# Just enough to test different scenarios.
class MockTradingSystem:
    def __init__(self):
        self.orders = {}
        self.trades = []
        self.order_id_counter = 1
        
        # Some dummy products to trade
        self.products = {
            "MSFT": {"last_price": 300.0},
            "NVDA": {"last_price": 800.0},
            "MSFT_OPT_C310_251231": {"type": "Option", "strike": 310.0, "expiry": "2025-12-31"}
        }

    def _is_order_valid(self, order):
        """Basic validation for an incoming order."""
        required_fields = ['product', 'type', 'side', 'quantity']
        if not all(k in order for k in required_fields):
            return False, "Invalid order: missing one or more required fields."
        if order['product'] not in self.products:
            return False, "Unknown product."
        if order['type'] in ['LIMIT', 'STOP_LOSS'] and 'price' not in order:
            return False, "Price is required for this order type."
        if order['quantity'] <= 0:
            return False, "Quantity must be a positive number."
        return True, "Valid"

    def submit_order(self, order):
        """Submits a new order to the system."""
        is_valid, msg = self._is_order_valid(order)
        if not is_valid:
            return None, msg

        order_id = self.order_id_counter
        self.orders[order_id] = {
            "id": order_id,
            "timestamp": datetime.datetime.now(),
            "status": "OPEN",
            **order
        }
        self.order_id_counter += 1
        
        # After a new order is added, we should try to match it.
        self._try_to_match_orders()
            
        return order_id, "Order accepted."

    def cancel_order(self, order_id):
        """Cancels an existing, open order."""
        if order_id not in self.orders:
            return False, "Order ID not found."
        
        order_to_cancel = self.orders[order_id]
        if order_to_cancel["status"] != "OPEN":
            return False, "Cannot cancel an order that is not open."
            
        order_to_cancel["status"] = "CANCELED"
        return True, "Order successfully canceled."

    def get_order_book(self):
        """Returns a list of all currently open orders."""
        return [o for o in self.orders.values() if o['status'] == 'OPEN']

    def get_trade_history(self):
        """Returns a list of all executed trades."""
        return self.trades

    def _try_to_match_orders(self):
        # This is a very basic matching engine. A real one would be much more complex.
        # It just iterates through open orders and tries to find a match.
        open_orders = self.get_order_book()
        buy_orders = sorted([o for o in open_orders if o['side'] == 'BUY'], key=lambda x: x.get('price', 0), reverse=True)
        sell_orders = sorted([o for o in open_orders if o['side'] == 'SELL'], key=lambda x: x.get('price', 0))

        for buy in buy_orders:
            for sell in sell_orders:
                # Check if orders are still open and for the same product
                if buy['status'] == 'OPEN' and sell['status'] == 'OPEN' and buy['product'] == sell['product']:
                    # Simple price check for limit orders
                    if buy.get('price', 0) >= sell.get('price', 0):
                        self._execute_trade(buy, sell)

    def _execute_trade(self, buy_order, sell_order):
        # For simplicity, the trade price is the sell order's price.
        trade_price = sell_order.get('price') 
        trade_quantity = min(buy_order['quantity'], sell_order['quantity'])

        trade = {
            "trade_id": len(self.trades) + 1,
            "timestamp": datetime.datetime.now(),
            "product": buy_order['product'],
            "quantity": trade_quantity,
            "price": trade_price
        }
        self.trades.append(trade)
        
        # Update the quantities of the orders involved in the trade
        buy_order['quantity'] -= trade_quantity
        sell_order['quantity'] -= trade_quantity
        
        # Mark orders as FILLED if their quantity is now zero
        if buy_order['quantity'] == 0:
            buy_order['status'] = 'FILLED'
        if sell_order['quantity'] == 0:
            sell_order['status'] = 'FILLED'

    def generate_regulatory_report(self, report_date=None):
        """Generates a CSV report of trades for a specific day."""
        if report_date is None:
            report_date = datetime.date.today()
        
        filename = f"MIFID_report_{report_date.strftime('%Y-%m-%d')}.csv"
        
        with open(filename, 'w', newline='') as csvfile:
            fieldnames = ['trade_id', 'timestamp', 'product', 'quantity', 'price']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for trade in self.trades:
                # Make sure the trade happened on the report date
                if trade['timestamp'].date() == report_date:
                    writer.writerow(trade)
        return filename
        return filename

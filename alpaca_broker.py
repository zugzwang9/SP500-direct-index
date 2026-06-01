import os
from dotenv import load_dotenv
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce

load_dotenv()

class AlpacaBroker:
    def __init__(self):
        api_key = os.getenv('ALPACA_API_KEY')
        secret_key = os.getenv('ALPACA_SECRET_KEY')
        self.client = TradingClient(api_key, secret_key, paper=True)

    def get_account_equity(self):
        account = self.client.get_account()
        return float(account.equity)

    def place_fractional_order(self, symbol, dollar_amount):
        if dollar_amount < 1.00:
            print(f"Skipping {symbol}: Allocation amount (${dollar_amount:.2f}) is below the $1.00 minimum.")
            return

        alpaca_symbol = symbol.replace('-', '.')

        order_data = MarketOrderRequest(
            symbol=alpaca_symbol,
            notional=dollar_amount,
            side=OrderSide.BUY,
            time_in_force=TimeInForce.DAY
        )

        try:
            self.client.submit_order(order_data)
            print(f"Order Executed: Bought {alpaca_symbol} for ${dollar_amount:.2f}")
        except Exception as e:
            print(f"Error executing order for asset {alpaca_symbol}: {e}")

    def get_portfolio_positions(self):
        try:
            positions = self.client.get_all_positions()
            portfolio_map = {pos.symbol.replace('.', '-'): float(pos.market_value) for pos in positions}
            return portfolio_map
        except Exception as e:
            print(f"Error fetching existing assets from Alpaca API: {e}")
            return {}
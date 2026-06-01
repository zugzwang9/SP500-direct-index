import sys
from fetch_data import get_sp500_tickers, calculate_market_cap_weights
from alpaca_broker import AlpacaBroker

def main():

    try:
        broker = AlpacaBroker()
        available_equity = broker.get_account_equity()
        portfolio_positions = broker.get_portfolio_positions()
        
        account_details = broker.client.get_account()
        available_buying_power = float(account_details.buying_power)
        
        print("=== S&P 500 Direct Indexer ===")
        print("Connected to Alpaca.\n")
        print(f"Total Account Equity: ${available_equity:,.2f}")
        print(f"Available Buying Power: ${available_buying_power:,.2f}")
        print(f"Portfolio exposure: {len(portfolio_positions)} assets")
    except Exception as e:
        print(f"Error connecting to Alpaca API")
        sys.exit(1)

    while True:
        try:
            user_input = input(f"\nEnter the amount of capital you want to invest: $")
            investment_amount = float(user_input.replace(",", ""))
            
            if investment_amount <= 0:
                print("Investment allocation amount must be greater than $0.")
            elif investment_amount > available_buying_power:
                print(f"Requested amount (${investment_amount:,.2f}) exceeds your live buying power (${available_buying_power:,.2f})!")
            else:
                break
        except ValueError:
            print("Invalid input. Please enter a valid number.")

    tickers = get_sp500_tickers()
    weights = calculate_market_cap_weights(tickers)
    
    if not weights:
        print("No market cap weights generated. Aborting execution.")
        sys.exit(1)
    
    target_total_portfolio_value = available_equity + investment_amount
    print(f"\nTarget Total Portfolio Value after optimization: ${target_total_portfolio_value:,.2f}\n")

    orders_to_execute = {}
    skipped_orders = {}
    total_allocated_this_run = 0.0

    for ticker, weight in weights.items():
        ideal_stock_value = target_total_portfolio_value * weight
        current_stock_value = portfolio_positions.get(ticker, 0.0)
        buy_delta = ideal_stock_value - current_stock_value
        
        if buy_delta >= 1.00:
            final_order_amount = round(buy_delta, 2)
            orders_to_execute[ticker] = final_order_amount
            total_allocated_this_run += final_order_amount
        else:
            display_delta = max(0.0, buy_delta)
            skipped_orders[ticker] = (round(display_delta, 2), weight)

    if total_allocated_this_run > investment_amount:
        print("Portfolio required more than your new cash deposit to reach perfect weighting.")
        print(f"Required: ${total_allocated_this_run:.2f} | Deposited: ${investment_amount:.2f}\n")
        
        scaling_factor = investment_amount / total_allocated_this_run
        total_allocated_this_run = 0.0
        adjusted_orders = {}
        
        for ticker, amount in orders_to_execute.items():
            scaled_amount = int(amount * scaling_factor * 100) / 100.0
            if scaled_amount >= 1.00:
                adjusted_orders[ticker] = scaled_amount
                total_allocated_this_run += scaled_amount
            else:
                skipped_orders[ticker] = (scaled_amount, weights[ticker])
        orders_to_execute = adjusted_orders

    remaining_cash = max(0.0, round(investment_amount - total_allocated_this_run, 2))

    print("="*85)
    print(f"{'Ticker':<10} | {'Weight (%)':<12} | {'Buy Allocation Amount':<25} | {'Status'}")
    print("="*85)
    
    for ticker, amount in sorted(orders_to_execute.items(), key=lambda x: x[1], reverse=True):
        pct = weights[ticker] * 100
        print(f"{ticker:<10} | {pct:>10.4f}% | ${amount:>23.2f} | Ready to invest")
        
    for ticker, (amount, weight) in sorted(skipped_orders.items(), key=lambda x: x[1], reverse=True):
        pct = weight * 100
        print(f"{ticker:<10} | {pct:>10.4f}% | ${amount:>23.2f} | \033[91mSKIPPED (Below Alpaca $1.00 minimum)\033[0m")
    print("="*85 + "\n")

    print(f"Total buy orders generated: {len(orders_to_execute)}")
    print(f"Total orders skipped this round: {len(skipped_orders)}")
    print(f"Actual cash to be deployed: ${total_allocated_this_run:.2f}")
    print(f"Leftover cash unallocated: ${remaining_cash:.2f}\n")

    if not orders_to_execute:
        print("No valid orders could be parsed. Target thresholds not met. Aborting.")
        sys.exit(0)

    confirm = input(f"Execute these {len(orders_to_execute)} orders on Alpaca now? (y/n): ").strip().lower()
    if confirm in ['y', 'yes']:
        print("\n--- Executing Orders --")
        success_count = 0
        for ticker, amount in orders_to_execute.items():
            try:
                broker.place_fractional_order(ticker, amount)
                success_count += 1
            except Exception as e:
                print(f"Execution error on asset {ticker}: {e}")
        print(f"\nSuccessfully submitted {success_count} orders. View at https://alpaca.markets/.")
    else:
        print("\nTransaction cancelled by user request.")

if __name__ == "__main__":
    main()
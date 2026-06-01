import pandas as pd
import requests
import yfinance as yf
from io import StringIO
import concurrent.futures

def get_sp500_tickers():
    print("Fetching S&P 500 tickers from Wikipedia...")
    url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    
    table = pd.read_html(StringIO(response.text))[0]
    
    tickers = table['Symbol'].tolist()
    tickers = [str(ticker).strip().replace('.', '-') for ticker in tickers]
    
    return tickers


def _fetch_single_mcap(ticker):
    try:
        stock = yf.Ticker(ticker)
        mcap = stock.info.get('marketCap', 0)
        return ticker, mcap
    except Exception:
        return ticker, 0


def calculate_market_cap_weights(tickers):
    print(f"Fetching market caps for {len(tickers)} companies. Hold on...")
    market_caps = {}
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=15) as executor:
        futures = {executor.submit(_fetch_single_mcap, ticker): ticker for ticker in tickers}
        
        for future in concurrent.futures.as_completed(futures):
            ticker, mcap = future.result()
            if mcap and mcap > 0:
                market_caps[ticker] = mcap

    total_market_cap = sum(market_caps.values())
    
    if total_market_cap == 0:
        print("Market cap is 0. Check your internet connection or data source.")
        return {}
        
    weights = {ticker: (mcap / total_market_cap) for ticker, mcap in market_caps.items()}
    sorted_weights = dict(sorted(weights.items(), key=lambda item: item[1], reverse=True))
    
    loaded_count = len(sorted_weights)
    total_count = len(tickers)
    
    if loaded_count < total_count:
        print(f"Successfully loaded data for {loaded_count} out of {total_count} companies. (Run again if not {total_count}/{total_count})")
    else:
        print(f"Successfully loaded data for {loaded_count} out of {total_count} companies.")
        
    return sorted_weights
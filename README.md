# S&P 500 Direct Indexing

A Python script to handle direct indexing into the S&P 500 using Alpaca Trading API. 

* **Step 1:** Connects to your Alpaca account to pull your total balance, your available buying power, and a list of the exact stocks you currently own.
* **Step 2:** Scrapes Wikipedia to get the up-to-date list of S&P 500 companies and pulls their current market values from Yahoo Finance to calculate their weights.
* **Step 3:** Takes your inputted deposit amount, determines what percentage of that cash belongs to each company based on its market weight, and calculates the exact dollar allocation needed to fill the tracking gaps.
* **Step 4:** Since Alpaca has a strict $1.00 minimum for fractional shares, the script automatically ignores any tiny buy orders under $1.00, leaving them to be picked up on your next deposit.
* **Step 5:** Shows you a summary of the game plan and asks confirmation from the user before sending the whole batch of orders to Alpaca to be executed.

## Setup

1. Clone the repository and open folder:

2. Install the required libraries:
    pip install alpaca-py pandas lxml python-dotenv requests yfinance

3. Create .env file and add Alpaca keys:
    ALPACA_API_KEY=
    ALPACA_SECRET_KEY=
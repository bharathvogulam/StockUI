import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

symbol = 'HAL.BO'
start_date = (datetime.now() - timedelta(days=5*365)).strftime('%Y-%m-%d')
print('start_date', start_date)
stock_data = yf.download(symbol, start=start_date, end=datetime.now().strftime('%Y-%m-%d'))
print('stock_data type', type(stock_data))
print(stock_data.head())
print('index', stock_data.index, 'dtype', stock_data.index.dtype)
print('empty', stock_data.empty)
print('index class', stock_data.index.__class__)
stock_data.index = pd.to_datetime(stock_data.index)
print('after convert index', stock_data.index, 'dtype', stock_data.index.dtype, 'class', stock_data.index.__class__)

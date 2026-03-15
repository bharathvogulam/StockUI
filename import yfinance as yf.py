import yfinance as yf

# Download historical data for a single stock
data = yf.download('AAPL', start='2023-01-01', end='2023-01-05')
print(data.Close)

# Download for multiple stocks
data = yf.download(['AAPL', 'MSFT', 'GOOGL'], start='2023-01-01', end='2023-01-05')
print(data)

# Using Ticker object for more details
ticker = yf.Ticker('AAPL')
hist = ticker.history(period='1y')
print(hist)

# Different intervals (1m, 5m, 15m, 30m, 60m, 1d, 1wk, 1mo)
data = yf.download('AAPL', start='2024-01-01', end='2024-01-05', interval='1d')
print(data)

# Get additional info
info = ticker.info
print(f"Company: {info.get('longName')}")
print(f"Sector: {info.get('sector')}")
print(f"Current Price: {info.get('currentPrice')}")
# Stock SIP Calculator - India Edition

A React + Flask web application to calculate SIP (Systematic Investment Plan) returns for Indian stocks.

## 📋 Features

- **Input Stock Symbol**: Enter Indian stock codes (NSE) like INFY, TCS, RELIANCE
- **Select Investment Period**: Choose 1-5 years (auto-converts to months)
- **Automatic Calculations**:
  - Monthly average investment amount (using opening prices)
  - Total invested amount
  - Current portfolio value
  - Gains/Losses
  - ROI percentage

## 🚀 Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 16+

### Installation

1. **Install Flask dependencies**:
```bash
pip install flask flask-cors pandas yfinance
```

2. **Install React dependencies**:
```bash
cd frontend
npm install
```

Or run the setup script:
- Windows: `setup.bat`
- macOS/Linux: `bash setup.sh`

## 📱 Running the Application

### Option 1: Development Mode (Recommended)

**Terminal 1 - Start React Development Server**:
```bash
cd frontend
npm run dev
```
This starts the React app at `http://localhost:3000`

**Terminal 2 - Start Flask Backend**:
```bash
python app.py
```
Flask runs at `http://127.0.0.1:5000`

### Option 2: Production Build

Build React:
```bash
cd frontend
npm run build
```

Then run Flask (it will serve the built React app):
```bash
python app.py
```

## 📂 Project Structure

```
UI/
├── app.py                 # Flask backend with API endpoints
├── frontend/
│   ├── src/
│   │   ├── App.jsx       # Main React component
│   │   ├── main.jsx      # Entry point
│   │   ├── components/
│   │   │   ├── StockInput.jsx    # Input form
│   │   │   └── Results.jsx        # Results display
│   │   └── App.css       # Styles
│   ├── package.json      # React dependencies
│   ├── vite.config.js    # Vite configuration with proxy
│   └── index.html        # HTML template
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## 🔌 API Endpoints

### POST /api/calculate

**Request**:
```json
{
  "symbol": "INFY",
  "years": 1
}
```

**Response**:
```json
{
  "symbol": "INFY",
  "years": 1,
  "months": 12,
  "monthly_open_price": 1234.56,
  "total_invested": 14814,
  "current_price": 1500,
  "portfolio_value": 18000,
  "gains": 3186,
  "roi": 21
}
```

## 💡 How It Works

1. **User Input**: Enter stock symbol (NSE) and select years (1-5)
2. **Data Fetch**: Backend fetches historical data from Yahoo Finance
3. **Monthly Calculation**: 
   - Resamples daily data to monthly intervals
   - Calculates average opening price per month
   - Total invested = average monthly price × number of months
4. **Current Value**: Fetches latest stock price
   - Portfolio value = current price × number of months
5. **Returns**: 
   - Gains = Portfolio value - Total invested
   - ROI = (Gains / Total invested) × 100

## ⚠️ Notes

- Uses NSE (National Stock Exchange) symbols with `.NS` suffix
- Historical data limited to 5 years maximum
- Requires internet connection to fetch stock data
- Uses Yahoo Finance API (free, no API key required)

## 🐛 Troubleshooting

**"No historical data available"**: Symbol might not exist or be unavailable on Yahoo Finance

**CORS errors**: Make sure Flask is running with CORS enabled

**npm packages not found**: Run `npm install` in the frontend folder

## 🔄 Development

To modify styles, edit CSS files in `frontend/src/components/`

To update calculations, modify `fetch_stock_data()` in `app.py`

To add new features, create new React components in `frontend/src/components/`

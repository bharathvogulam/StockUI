from flask import Flask, jsonify, request, render_template, redirect, url_for
from flask_cors import CORS
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

try:
    from nsepy import get_history
    USE_NSEPY = True
except ImportError:
    import yfinance as yf
    USE_NSEPY = False

app = Flask(__name__)
CORS(app)

def get_date_range(period):
    """Get start and end dates based on period string"""
    end_date = datetime.now()
    
    period_map = {
        '1m': timedelta(days=30),
        '3m': timedelta(days=90),
        '6m': timedelta(days=180),
        '1y': timedelta(days=365),
        '2y': timedelta(days=730),
        '5y': timedelta(days=1825)
    }
    
    days = period_map.get(period, timedelta(days=30))
    start_date = end_date - days
    
    return start_date, end_date

def fetch_stock_data(company_name, period='1m'):
    """
    Fetch closing prices for a given company ticker and time period
    Returns detailed data including statistics and moving averages
    """
    try:
        start_date, end_date = get_date_range(period)
        
        print(f"Downloading {company_name.upper()} from {start_date.date()} to {end_date.date()} (Period: {period})")
        
        data = yf.download(company_name.upper(), start=start_date, end=end_date, progress=False)
        
        if data.empty:
            print(f"No data returned for {company_name}")
            return None
        
        # Reset index to convert index (Datetime) to column
        data = data.reset_index()
        
        # Handle MultiIndex columns (when downloading certain stocks)
        if isinstance(data.columns, pd.MultiIndex):
            # Flatten the MultiIndex columns
            data.columns = ['_'.join(col).strip('_') if col[1] else col[0] for col in data.columns.values]
        
        # Get Close column
        close_col = None
        if 'Close' in data.columns:
            close_col = 'Close'
        else:
            close_cols = [col for col in data.columns if 'close' in col.lower()]
            if close_cols:
                close_col = close_cols[0]
        
        if close_col is None:
            print(f"Could not find Close column. Available columns: {list(data.columns)}")
            return None
        
        # Rename for easier handling
        data = data.rename(columns={'Date': 'Date', close_col: 'Close'})
        data['Date'] = pd.to_datetime(data['Date'])
        
        # Calculate moving averages based on period
        if period == '1m':
            ma_short = 7
            ma_long = 14
        elif period in ['3m', '6m']:
            ma_short = 20
            ma_long = 50
        else:  # 1y, 2y, 5y
            ma_short = 50
            ma_long = 200
        
        data['MA_Short'] = data['Close'].rolling(window=ma_short, min_periods=1).mean()
        data['MA_Long'] = data['Close'].rolling(window=ma_long, min_periods=1).mean()
        
        # Calculate statistics
        stats = {
            'ticker': company_name.upper(),
            'period': period,
            'min': round(float(data['Close'].min()), 2),
            'max': round(float(data['Close'].max()), 2),
            'avg': round(float(data['Close'].mean()), 2),
            'std': round(float(data['Close'].std()), 2),
            'current': round(float(data['Close'].iloc[-1]), 2),
            'previous': round(float(data['Close'].iloc[0]), 2),
            'change': round(float(data['Close'].iloc[-1] - data['Close'].iloc[0]), 2),
            'change_pct': round(float((data['Close'].iloc[-1] - data['Close'].iloc[0]) / data['Close'].iloc[0] * 100), 2)
        }
        
        # Format data for display
        result_data = []
        for _, row in data.iterrows():
            result_data.append({
                'date': row['Date'].strftime('%Y-%m-%d'),
                'close': round(row['Close'], 2),
                'ma_short': round(row['MA_Short'], 2),
                'ma_long': round(row['MA_Long'], 2)
            })
        
        print(f"Successfully processed {len(result_data)} records for {company_name.upper()}")
        
        period_labels = {
            '1m': 'Last 1 Month',
            '3m': 'Last 3 Months',
            '6m': 'Last 6 Months',
            '1y': 'Last 1 Year',
            '2y': 'Last 2 Years',
            '5y': 'Last 5 Years'
        }
        
        return {
            'company_name': company_name.upper(),
            'data': result_data,
            'stats': stats,
            'count': len(result_data),
            'period_label': period_labels.get(period, 'Last 1 Month'),
            'date_range': f"{result_data[0]['date']} to {result_data[-1]['date']}"
        }
    
    except Exception as e:
        print(f"Error fetching data for {company_name}: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def create_price_chart(result):
    """Create interactive price chart with moving averages using Plotly"""
    try:
        df_dict = result['data']
        dates = [d['date'] for d in df_dict]
        closes = [d['close'] for d in df_dict]
        ma_short = [d['ma_short'] for d in df_dict]
        ma_long = [d['ma_long'] for d in df_dict]
        
        # Determine MA labels based on period
        period = result['stats']['period']
        period_ma_labels = {
            '1m': ('7-Day MA', '14-Day MA'),
            '3m': ('20-Day MA', '50-Day MA'),
            '6m': ('20-Day MA', '50-Day MA'),
            '1y': ('50-Day MA', '200-Day MA'),
            '2y': ('50-Day MA', '200-Day MA'),
            '5y': ('50-Day MA', '200-Day MA')
        }
        
        ma_short_label, ma_long_label = period_ma_labels.get(period, ('7-Day MA', '14-Day MA'))
        
        fig = go.Figure()
        
        # Closing price
        fig.add_trace(go.Scatter(
            x=dates, y=closes,
            mode='lines',
            name='Closing Price',
            line=dict(color='#1f77b4', width=2),
            hovertemplate='<b>%{x}</b><br>Price: $%{y:.2f}<extra></extra>'
        ))
        
        # Short MA
        fig.add_trace(go.Scatter(
            x=dates, y=ma_short,
            mode='lines',
            name=ma_short_label,
            line=dict(color='#ff7f0e', width=1, dash='dash'),
            hovertemplate='<b>%{x}</b><br>' + ma_short_label + ': $%{y:.2f}<extra></extra>'
        ))
        
        # Long MA
        fig.add_trace(go.Scatter(
            x=dates, y=ma_long,
            mode='lines',
            name=ma_long_label,
            line=dict(color='#2ca02c', width=1, dash='dash'),
            hovertemplate='<b>%{x}</b><br>' + ma_long_label + ': $%{y:.2f}<extra></extra>'
        ))
        
        fig.update_layout(
            title=f"{result['company_name']} - {result['period_label']} Price Trend",
            xaxis_title="Date",
            yaxis_title="Price ($)",
            hovermode='x unified',
            template='plotly_white',
            height=500,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        
        return fig.to_html(include_plotlyjs='cdn', div_id='price_chart')
    except Exception as e:
        print(f"Error creating chart: {str(e)}")
        return None

def create_comparison_chart(results):
    """Create comparison chart for multiple stocks"""
    try:
        fig = go.Figure()
        
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
        
        for idx, result in enumerate(results):
            df_dict = result['data']
            dates = [d['date'] for d in df_dict]
            closes = [d['close'] for d in df_dict]
            
            # Normalize prices to 100 for comparison
            normalized = [(c / closes[0]) * 100 for c in closes]
            
            fig.add_trace(go.Scatter(
                x=dates, y=normalized,
                mode='lines',
                name=result['company_name'],
                line=dict(color=colors[idx % len(colors)], width=2),
                hovertemplate='<b>%{x}</b><br>' + result['company_name'] + ': %{y:.1f}%<extra></extra>'
            ))
        
        fig.update_layout(
            title="Stock Comparison (Normalized to 100)",
            xaxis_title="Date",
            yaxis_title="Normalized Price Index",
            hovermode='x unified',
            template='plotly_white',
            height=500,
            margin=dict(l=50, r=50, t=50, b=50)
        )
        
        return fig.to_html(include_plotlyjs='cdn', div_id='comparison_chart')
    except Exception as e:
        print(f"Error creating comparison chart: {str(e)}")
        return None

@app.route('/', methods=['GET', 'POST'])
def index():
    """Serve the index page and handle form submission"""
    if request.method == 'POST':
        company_input = request.form.get('company_names', '').strip()
        period = request.form.get('period', '1m').strip()
        
        if not company_input:
            return render_template('index.html', error='Please enter at least one company ticker')
        
        # Split input by comma and clean up
        tickers = [t.strip().upper() for t in company_input.split(',') if t.strip()]
        
        if not tickers:
            return render_template('index.html', error='Please enter valid ticker symbols')
        
        # Fetch data for all tickers
        results = []
        for ticker in tickers:
            result = fetch_stock_data(ticker, period)
            if result:
                results.append(result)
            else:
                return render_template('index.html', error=f'Could not find data for {ticker}. Please enter valid ticker symbols (e.g., AAPL, GOOGL, MSFT)')
        
        if not results:
            return render_template('index.html', error='Could not fetch data for any of the provided symbols')
        
        # Generate charts
        single_chart = create_price_chart(results[0]) if results else None
        comparison_chart = None
        
        if len(results) > 1:
            comparison_chart = create_comparison_chart(results)
        
        return render_template('result.html', 
                             results=results,
                             single_chart=single_chart,
                             comparison_chart=comparison_chart,
                             num_stocks=len(results))
    
    return render_template('index.html')

@app.route('/api/calculate', methods=['POST'])
def calculate():
    """API endpoint to fetch stock data"""
    try:
        data = request.get_json()
        symbol = data.get('symbol', '').strip()
        period = data.get('period', '1m')
        
        if not symbol:
            return jsonify({'error': 'Stock symbol is required'}), 400
        
        symbol = symbol.upper()
        
        result = fetch_stock_data(symbol, period)
        
        if result is None:
            return jsonify({
                'error': f'Unable to fetch data for {symbol}. Please try a different stock symbol or check the ticker spelling.'
            }), 404
        
        return jsonify(result)
    except Exception as e:
        print(f"Error in calculate endpoint: {str(e)}")
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/react')
def serve_react():
    """Serve the React app (if available)"""
    try:
        with open('frontend/dist/index.html', 'r') as f:
            return f.read()
    except FileNotFoundError:
        return jsonify({
            'message': 'React app not built yet. Run: npm install && npm run build in the frontend folder',
            'hint': 'For development, run the React app separately: npm run dev in the frontend folder'
        }), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
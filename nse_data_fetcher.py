"""
Hybrid NSE Data Fetcher
Uses NSEPython for real-time data and Yahoo Finance as fallback
"""

from nsepython import nse_quote, nse_eq
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import time

class NSEDataFetcher:
    """Hybrid data fetcher using NSEPython (primary) and Yahoo Finance (fallback)"""
    
    def __init__(self):
        self.use_nse = True  # Primary source
        self.use_yahoo = True  # Fallback
        self.nse_success = 0
        self.yahoo_fallback = 0
        self.failures = 0
        
    def get_quote(self, symbol):
        """
        Get real-time quote for NSE stock
        symbol: Stock symbol without .NS suffix (e.g., 'TCS', 'INFY')
        """
        try:
            if self.use_nse:
                # NSEPython returns live data
                quote = nse_quote(symbol)
                if quote and isinstance(quote, dict):
                    self.nse_success += 1
                    return {
                        'symbol': symbol,
                        'ltp': quote.get('lastPrice'),
                        'open': quote.get('open'),
                        'high': quote.get('dayHigh'),
                        'low': quote.get('dayLow'),
                        'close': quote.get('previousClose'),
                        'volume': quote.get('totalTradedVolume'),
                        'change': quote.get('change'),
                        'pchange': quote.get('pChange'),
                        'timestamp': datetime.now(),
                        'source': 'NSEPython'
                    }
        except Exception as e:
            pass  # Silently fallback to Yahoo
        
        # Fallback to Yahoo Finance
        try:
            if self.use_yahoo:
                ticker = yf.Ticker(f"{symbol}.NS")
                info = ticker.history(period='1d', interval='1m')
                if len(info) > 0:
                    last = info.iloc[-1]
                    first = info.iloc[0]
                    self.yahoo_fallback += 1
                    return {
                        'symbol': symbol,
                        'ltp': float(last['Close']),
                        'open': float(first['Open']),
                        'high': float(info['High'].max()),
                        'low': float(info['Low'].min()),
                        'close': float(first['Open']),
                        'volume': float(info['Volume'].sum()),
                        'change': float(last['Close'] - first['Open']),
                        'pchange': ((last['Close'] - first['Open']) / first['Open']) * 100,
                        'timestamp': datetime.now(),
                        'source': 'YahooFinance'
                    }
        except Exception as e:
            pass  # Silently fail
        
        self.failures += 1
        return None
    
    def get_intraday_data(self, symbol, interval='5m', backtest_date=None):
        """
        Get intraday 5-minute data
        For backtesting or historical analysis, use Yahoo Finance
        For live data, try NSEPython first
        """
        try:
            # For backtesting or historical data, use Yahoo Finance
            if backtest_date:
                start_date = backtest_date
                end_date = pd.to_datetime(backtest_date) + pd.Timedelta(days=1)
                
                ticker_symbol = f"{symbol}.NS"
                
                # THREAD-SAFE: Use Ticker instance (each thread gets its own)
                ticker = yf.Ticker(ticker_symbol)
                data = ticker.history(
                    start=start_date,
                    end=end_date.strftime('%Y-%m-%d'),
                    interval=interval,
                    auto_adjust=False,  # Optimization
                    prepost=False  # Optimization
                )
                
                if len(data) > 0:
                    # CRITICAL FIX: Create deep copy IMMEDIATELY
                    data = data.copy(deep=True)
                    
                    # Add Symbol column
                    data['Symbol'] = symbol
                    
                    # DEBUG: Add unique marker
                    data.attrs['_fetch_id'] = f"{symbol}_{id(data)}"
                    
                    return data
            else:
                # Live mode - THREAD-SAFE: Use Ticker instance
                ticker_symbol = f"{symbol}.NS"
                ticker = yf.Ticker(ticker_symbol)
                data = ticker.history(
                    period='1d',
                    interval=interval,
                    auto_adjust=False,  # Optimization (same as backtest)
                    prepost=False  # Optimization (same as backtest)
                )
                
                if len(data) > 0:
                    # CRITICAL FIX: Create deep copy IMMEDIATELY
                    data = data.copy(deep=True)
                    
                    # Add Symbol column
                    data['Symbol'] = symbol
                    
                    # DEBUG: Add unique marker (same as backtest)
                    data.attrs['_fetch_id'] = f"{symbol}_{id(data)}"
                    
                    return data
        except Exception as e:
            print(f"⚠️  Error fetching intraday data for {symbol}: {str(e)[:80]}")
        
        return None
    
    def get_historical_volume(self, symbol, days=20):
        """Get average daily volume (Yahoo Finance is better for this)"""
        try:
            ticker = yf.Ticker(f"{symbol}.NS")
            data = ticker.history(period='20d')
            if len(data) > 0:
                return data['Volume'].tail(days).mean()
        except Exception as e:
            print(f"⚠️  Error fetching volume for {symbol}: {str(e)[:50]}")
        
        return 0
    
    def get_nifty50_stocks(self):
        """Get list of Nifty 50 stocks (using fallback list)"""
        # NSEPython doesn't provide index constituents easily
        # Using curated list
        return [
            'TCS', 'INFY', 'WIPRO', 'HCLTECH', 'TECHM',
            'ICICIBANK', 'HDFCBANK', 'AXISBANK', 'SBIN', 'KOTAKBANK',
            'RELIANCE', 'ITC', 'HINDUNILVR', 'MARUTI', 'TATAMOTORS',
            'ASIANPAINT', 'SUNPHARMA', 'DRREDDY', 'CIPLA', 'BAJFINANCE',
            'TITAN', 'ULTRACEMCO', 'NESTLEIND', 'BRITANNIA', 'DABUR'
        ]
    
    def get_nifty200_stocks(self):
        """Get list of Nifty 200 stocks"""
        # Using curated fallback list
        return self._get_fallback_nifty200()
    
    def _get_fallback_nifty200(self):
        """Fallback Nifty 200 stock list"""
        return [
            # IT Sector
            'TCS', 'INFY', 'WIPRO', 'HCLTECH', 'TECHM', 'LTTS', 'COFORGE', 'MPHASIS', 'PERSISTENT',
            
            # Banking
            'ICICIBANK', 'HDFCBANK', 'AXISBANK', 'SBIN', 'KOTAKBANK', 'INDUSINDBK', 
            'BANKBARODA', 'PNB', 'FEDERALBNK', 'IDFCFIRSTB', 'BANDHANBNK',
            
            # Financial Services
            'BAJAJFINSV', 'BAJFINANCE', 'CHOLAFIN', 'LICHSGFIN', 'MUTHOOTFIN', 
            'PFC', 'RECLTD', 'SHRIRAMFIN',
            
            # Auto
            'TATAMOTORS', 'MARUTI', 'M&M', 'EICHERMOT', 'HEROMOTOCO', 'BAJAJ-AUTO',
            'ASHOKLEY', 'TVSMOTOR', 'ESCORTS', 'APOLLOTYRE', 'MRF', 'MOTHERSON',
            
            # FMCG
            'HINDUNILVR', 'ITC', 'NESTLEIND', 'BRITANNIA', 'DABUR', 'MARICO',
            'GODREJCP', 'COLPAL', 'TATACONSUM',
            
            # Pharma
            'SUNPHARMA', 'DRREDDY', 'CIPLA', 'LUPIN', 'DIVISLAB', 'AUROPHARMA',
            'BIOCON', 'TORNTPHARM', 'ALKEM', 'IPCALAB', 'ZYDUSLIFE',
            
            # Metals & Mining
            'TATASTEEL', 'JSWSTEEL', 'HINDALCO', 'VEDL', 'JINDALSTEL', 'SAIL',
            'NMDC', 'HINDZINC', 'NATIONALUM', 'COALINDIA',
            
            # Energy
            'RELIANCE', 'ONGC', 'BPCL', 'IOC', 'GAIL', 'ADANIGREEN', 'ADANIPORTS',
            'POWERGRID', 'NTPC', 'TATAPOWER', 'ADANIPOWER', 'ADANIENT',
            
            # Cement
            'ULTRACEMCO', 'GRASIM', 'AMBUJACEM', 'ACC', 'RAMCOCEM', 'JKCEMENT',
            
            # Infrastructure
            'LT', 'DLF', 'GODREJPROP', 'OBEROIRLTY', 'INDUSTOWER',
            
            # Consumer Durables
            'ASIANPAINT', 'TITAN', 'PIDILITIND', 'BERGEPAINT', 'PAGEIND',
            'HAVELLS', 'VOLTAS', 'CROMPTON',
            
            # Capital Goods
            'BOSCHLTD', 'SIEMENS'
        ]
    
    def get_nifty_change(self):
        """Get Nifty 50 index daily change"""
        try:
            # Use NSEPython for Nifty index
            nifty_data = nse_eq("NIFTY 50")
            if nifty_data and isinstance(nifty_data, dict):
                pchange = nifty_data.get('pChange') or nifty_data.get('perChange')
                if pchange:
                    return float(pchange)
        except Exception as e:
            pass  # Silently fallback
        
        # Fallback to Yahoo Finance
        try:
            nifty = yf.download('^NSEI', period='1d', interval='5m', progress=False)
            if len(nifty) > 0:
                opening = float(nifty.iloc[0]['Open'])
                current = float(nifty.iloc[-1]['Close'])
                return ((current - opening) / opening) * 100
        except Exception as e:
            print(f"⚠️  Yahoo Nifty fetch failed: {str(e)[:50]}")
        
        return 0.0
    
    def get_stats(self):
        """Get usage statistics"""
        total = self.nse_success + self.yahoo_fallback + self.failures
        if total == 0:
            return "No data fetched yet"
        
        return f"""Data Source Statistics:
✅ NSEPython Success: {self.nse_success}/{total} ({100*self.nse_success/total:.1f}%)
🔄 Yahoo Fallback: {self.yahoo_fallback}/{total} ({100*self.yahoo_fallback/total:.1f}%)
❌ Failures: {self.failures}/{total} ({100*self.failures/total:.1f}%)
"""

# Global instance
nse_fetcher = NSEDataFetcher()

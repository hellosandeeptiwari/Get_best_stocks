"""
Simple Momentum Scanner - Find stocks that turned positive and stayed positive
No complex filters - just momentum tracking
OPTIMIZED with parallel processing for 5-10x faster scanning!
DUAL-SOURCE: NSEPython for real-time + Yahoo Finance fallback
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
from nse_data_fetcher import NSEDataFetcher
import warnings
warnings.filterwarnings('ignore')

class MomentumScanner:
    def __init__(self):
        # Initialize dual-source data fetcher
        self.data_fetcher = NSEDataFetcher()
        
        # Nifty 500 stocks - Comprehensive list
        self.stocks = [
            # Nifty 50
            'RELIANCE', 'TCS', 'HDFCBANK', 'INFY', 'ICICIBANK', 'HINDUNILVR', 'ITC', 'SBIN',
            'BHARTIARTL', 'KOTAKBANK', 'LT', 'AXISBANK', 'ASIANPAINT', 'MARUTI', 'TITAN',
            'SUNPHARMA', 'ULTRACEMCO', 'NESTLEIND', 'BAJFINANCE', 'HCLTECH', 'WIPRO',
            'ADANIENT', 'ONGC', 'NTPC', 'TATAMOTORS', 'POWERGRID', 'M&M', 'TECHM',
            'TATASTEEL', 'INDUSINDBK', 'BAJAJFINSV', 'COALINDIA', 'DIVISLAB', 'DRREDDY',
            'EICHERMOT', 'TATACONSUM', 'GRASIM', 'CIPLA', 'BRITANNIA', 'HINDALCO',
            'APOLLOHOSP', 'BAJAJ-AUTO', 'HEROMOTOCO', 'SBILIFE', 'ADANIPORTS', 'JSWSTEEL',
            'UPL', 'SHRIRAMFIN', 'HDFCLIFE', 'BPCL',
            # Next 150 (Nifty Next 50 + Midcap 100)
            'PIDILITIND', 'DABUR', 'GODREJCP', 'MARICO', 'COLPAL', 'MUTHOOTFIN', 'TORNTPHARM',
            'TVSMOTOR', 'BOSCHLTD', 'HAVELLS', 'SIEMENS', 'DLF', 'GAIL', 'IOC', 'VEDL',
            'CHOLAFIN', 'AMBUJACEM', 'BEL', 'INDIGO', 'ADANIPOWER', 'ADANIGREEN', 'TATAPOWER',
            'PFC', 'RECLTD', 'IRCTC', 'PNB', 'BANKBARODA', 'CANBK', 'UNIONBANK', 'IDFCFIRSTB',
            'FEDERALBNK', 'AUBANK', 'BANDHANBNK', 'INDUSTOWER', 'OFSS', 'MPHASIS', 'LTIM',
            'COFORGE', 'PERSISTENT', 'TRENT', 'DMART', 'JUBLFOOD', 'PAGEIND', 'MOTHERSON',
            'ESCORTS', 'ASHOKLEY', 'TATAELXSI', 'DIXON', 'VOLTAS', 'BLUESTARCO', 'WHIRLPOOL',
            'CROMPTON', 'CUMMINSIND', 'ABB', 'SCHAEFFLER', 'SUNDARMFIN', 'LICHSGFIN', 'ICICIGI',
            'SBICARD', 'BAJAJHLDNG', 'BERGEPAINT', 'INDIAMART', 'ZYDUSLIFE', 'AUROPHARMA',
            'LUPIN', 'BIOCON', 'ALKEM', 'LAURUSLABS', 'GLENMARK', 'GRANULES', 'IPCALAB',
            'SYNGENE', 'ABBOTINDIA', 'PFIZER', 'GLAXO', 'METROPOLIS', 'APOLLOTYRE', 'MRF',
            'BALKRISIND', 'TATACHEM', 'ATUL', 'DEEPAKNTR', 'GNFC', 'CHAMBLFERT', 'COROMANDEL',
            'UBL', 'RADICO', 'VBL', 'CCL', 'IGL', 'MGL', 'GUJGASLTD', 'PETRONET', 'ATGL',
            'CONCOR', 'IRFC', 'SONACOMS', 'EXIDEIND', 'BATAINDIA', 'RELAXO', 'PIIND', 'AFFLE',
            'ROUTE', 'CLEAN', 'HFCL', 'TTML', 'RAIN', 'JINDALSTEL', 'SAIL', 'NMDC', 'MOIL',
            'NATIONALUM', 'HINDZINC', 'ACC', 'SHREECEM', 'RAMCOCEM', 'JKCEMENT', 'CHOLAHLDNG',
            'SOLARINDS', 'RAJESHEXPO', 'THANGAMAYL', 'MANAPPURAM', 'CREDITACC', 'IIFL',
            'EDELWEISS', 'PNBHOUSING', 'APTUS', 'CANFINHOME', 'HOMEFIRST', 'AIAENG', 'GRINDWELL',
            'CARBORUNIV',
            # Additional 200+ liquid midcaps/smallcaps
            'ADANIENSOL', 'ADANITRANS', 'AJANTPHARM', 'APLLTD', 'ASTRAL', 'ATGL', 'AUROPHARMA',
            'BALKRISHNA', 'BANDHANBNK', 'BATAINDIA', 'BHARATFORG', 'BIOCON', 'BDL', 'BSOFT',
            'CANBK', 'CANFINHOME', 'CDSL', 'CESC', 'CHOLAFIN', 'CIPLA', 'COALINDIA', 'COFORGE',
            'COLPAL', 'CONCOR', 'COROMANDEL', 'CROMPTON', 'CUB', 'CUMMINSIND', 'DABUR', 'DELTACORP',
            'DEVYANI', 'DIVISLAB', 'DIXON', 'DLF', 'DMART', 'DRREDDY', 'EICHERMOT', 'ESCORTS',
            'FEDERALBNK', 'FORTIS', 'GAIL', 'GLENMARK', 'GMRINFRA', 'GNFC', 'GODREJCP', 'GODREJPROP',
            'GRANULES', 'GRASIM', 'GUJGASLTD', 'HAVELLS', 'HCLTECH', 'HDFCAMC', 'HDFCBANK',
            'HDFCLIFE', 'HINDALCO', 'HINDPETRO', 'HINDUNILVR', 'IBULHSGFIN', 'ICICIBANK',
            'ICICIGI', 'ICICIPRULI', 'IDEA', 'IDFCFIRSTB', 'IEX', 'IGL', 'INDHOTEL', 'INDIACEM',
            'INDIAMART', 'INDIANB', 'INDIGO', 'INDUSINDBK', 'INDUSTOWER', 'INFY', 'IOC', 'IPCALAB',
            'IRCTC', 'IRFC', 'ITC', 'JINDALSTEL', 'JKCEMENT', 'JSWSTEEL', 'JUBLFOOD', 'KOTAKBANK',
            'L&TFH', 'LALPATHLAB', 'LAURUSLABS', 'LICHSGFIN', 'LT', 'LTIM', 'LTTS', 'LUPIN',
            'M&M', 'M&MFIN', 'MANAPPURAM', 'MARICO', 'MARUTI', 'MCDOWELL', 'MCX', 'METROPOLIS',
            'MFSL', 'MGL', 'MOTHERSON', 'MPHASIS', 'MRF', 'MUTHOOTFIN', 'NAM-INDIA', 'NATIONALUM',
            'NAUKRI', 'NAVINFLUOR', 'NESTLEIND', 'NMDC', 'NTPC', 'OBEROIRLTY', 'OFSS', 'ONGC',
            'PAGEIND', 'PEL', 'PERSISTENT', 'PETRONET', 'PFC', 'PFIZER', 'PHOENIXLTD', 'PIDILITIND',
            'PIIND', 'PNB', 'POLYCAB', 'POWERGRID', 'PRAJIND', 'PRESTIGE', 'PVRINOX', 'RAIN',
            'RAJESHEXPO', 'RAMCOCEM', 'RECLTD', 'RELIANCE', 'SBICARD', 'SBILIFE', 'SBIN', 'SCHAEFFLER',
            'SHREECEM', 'SHRIRAMFIN', 'SIEMENS', 'SRF', 'SRTRANSFIN', 'SUNPHARMA', 'SUNTV', 'SYNGENE',
            'TATACHEM', 'TATACOMM', 'TATACONSUM', 'TATAELXSI', 'TATAMOTORS', 'TATAPOWER', 'TATASTEEL',
            'TCS', 'TECHM', 'TITAN', 'TORNTPHARM', 'TRENT', 'TVSMOTOR', 'UBL', 'ULTRACEMCO',
            'UNIONBANK', 'UPL', 'VEDL', 'VOLTAS', 'WHIRLPOOL', 'WIPRO', 'YESBANK', 'ZEEL', 'ZYDUSLIFE'
        ]
    
    def get_stock_data(self, symbol, date, max_retries=2):
        """
        Fetch 1-minute data with DUAL-SOURCE approach:
        1. Try NSEPython first (real-time NSE data)
        2. Fallback to Yahoo Finance if NSEPython fails
        
        Why downloads fail:
        1. Market closed (weekends/holidays) - No data available
        2. Stock delisted/renamed - Ticker changed
        3. API rate limiting - Too many requests
        4. 1-min data only available for recent dates (7-30 days)
        """
        for attempt in range(max_retries):
            try:
                # Try dual-source fetcher (NSEPython → Yahoo Finance)
                data = self.data_fetcher.get_intraday_data(
                    symbol=symbol,
                    interval='1m',
                    backtest_date=date.strftime('%Y-%m-%d')
                )
                
                if data is not None and not data.empty:
                    # Make a DEEP copy to prevent data sharing
                    data = data.copy(deep=True)
                    
                    # CRITICAL FIX: Flatten MultiIndex columns if present
                    if isinstance(data.columns, pd.MultiIndex):
                        # Take only the first level (price type: Open, High, Low, Close, Volume)
                        data.columns = data.columns.get_level_values(0)
                    
                    # Set symbol on each row to ensure proper tracking
                    data['Symbol'] = symbol
                    
                    # Reset index to ensure clean structure
                    if not isinstance(data.index, pd.DatetimeIndex):
                        data.index = pd.to_datetime(data.index)
                    
                    return data
                    
            except Exception as e:
                # Retry on failure (unless last attempt)
                if attempt < max_retries - 1:
                    continue
                return None
        
        return None
    
    def check_momentum_at_time(self, data, time_str, lookback_minutes=30, min_positive_duration=15):
        """
        BREAKOUT MOMENTUM STRATEGY
        Find stocks that are:
        1. Already positive (strong from open)
        2. Making new highs in recent period
        3. Breaking out with acceleration
        """
        try:
            if data is None or len(data) == 0:
                return None
            
            # Convert time string (HH:MM) to candle index
            # Market opens at 9:45 AM, 1-min candles
            hour, minute = map(int, time_str.split(':'))
            target_time = hour * 60 + minute
            market_open = 9 * 60 + 45  # 9:45 AM
            
            if target_time < market_open:
                return None
            
            # Calculate candle index (0-indexed) - 1 candle per minute
            minutes_elapsed = target_time - market_open
            candle_index = minutes_elapsed  # Direct mapping for 1-min candles
            
            if candle_index >= len(data):
                return None
            
            # Store full data for future price lookup - DEEP COPY
            full_data = data.copy(deep=True)
            
            # Only look at data up to this time
            data_subset = data.iloc[:candle_index + 1].copy(deep=True)
            
            if len(data_subset) < 10:  # EARLY DETECTION: Need only 10 candles (10 mins)
                return None
            
            # Get the open price (first candle of the day)
            # CRITICAL FIX: Extract values directly to avoid Series sharing in threads
            open_price = float(data_subset.iloc[0]['Open'])
            current_price = float(data_subset.iloc[-1]['Close'])
            symbol_debug = str(data_subset.iloc[0]['Symbol'])
            
            # === VOLUME ANALYSIS FOR BREAKOUT QUALITY ===
            # Get 20-day average volume from data fetcher (full day average)
            avg_volume_20d_full = self.data_fetcher.get_historical_volume(symbol_debug)
            
            # Calculate volume metrics for current session
            current_volume = int(data_subset['Volume'].sum())
            recent_10min_volume = int(data_subset.iloc[-10:]['Volume'].sum()) if len(data_subset) >= 10 else current_volume
            
            # CRITICAL FIX: Scale 20-day average to match current session time
            # Market is 375 minutes long (9:45 AM - 3:30 PM)
            # At 2:12 PM, we've had (14*60+12) - (9*60+45) = 267 minutes
            minutes_elapsed = len(data_subset)  # Each candle = 1 minute
            full_session_minutes = 375  # 6 hours 15 minutes
            
            # Scale the 20-day average proportionally
            avg_volume_20d = (avg_volume_20d_full * minutes_elapsed / full_session_minutes) if avg_volume_20d_full > 0 else 0
            
            # Volume surge ratio (current vs scaled 20-day average)
            volume_surge = (current_volume / avg_volume_20d * 100) if avg_volume_20d > 0 else 0
            
            # Buying pressure: Green candles vs Red candles volume
            green_volume = 0
            red_volume = 0
            for i in range(len(data_subset)):
                open_p = float(data_subset.iloc[i]['Open'])
                close_p = float(data_subset.iloc[i]['Close'])
                vol = int(data_subset.iloc[i]['Volume'])
                if close_p > open_p:
                    green_volume += vol
                else:
                    red_volume += vol
            
            buying_pressure = (green_volume / (green_volume + red_volume) * 100) if (green_volume + red_volume) > 0 else 50
            
            # Volume trend in last 10 minutes (is it accelerating?)
            if len(data_subset) >= 10:
                first_5min_vol = int(data_subset.iloc[-10:-5]['Volume'].sum())
                last_5min_vol = int(data_subset.iloc[-5:]['Volume'].sum())
                volume_acceleration = ((last_5min_vol - first_5min_vol) / first_5min_vol * 100) if first_5min_vol > 0 else 0
            else:
                volume_acceleration = 0
            
            # Calculate Breakout Strength Score (0-100)
            # Based on: Volume surge (40%), Buying pressure (30%), Volume acceleration (30%)
            strength_score = 0
            if volume_surge >= 200:  # 2x average = Strong (40 points)
                strength_score += 40
            elif volume_surge >= 150:  # 1.5x average = Good (30 points)
                strength_score += 30
            elif volume_surge >= 100:  # 1x average = Moderate (20 points)
                strength_score += 20
            
            if buying_pressure >= 70:  # 70%+ green = Strong (30 points)
                strength_score += 30
            elif buying_pressure >= 60:  # 60%+ green = Good (20 points)
                strength_score += 20
            elif buying_pressure >= 50:  # 50%+ green = Moderate (10 points)
                strength_score += 10
            
            if volume_acceleration > 50:  # Accelerating fast (30 points)
                strength_score += 30
            elif volume_acceleration > 0:  # Accelerating (20 points)
                strength_score += 20
            
            # === END VOLUME ANALYSIS ===
            
            # === VOLUME FILTERS (Option 2: Require BOTH candle + volume) ===
            # DEBUG: Uncomment below to see which stocks fail volume filters
            # if volume_surge < 50 or buying_pressure < 50:
            #     print(f"[VOL_FAIL] {symbol_debug}: Vol={volume_surge:.1f}%, Buy={buying_pressure:.1f}%, Accel={volume_acceleration:.1f}%")
            
            # VOLUME FILTER 1: Minimum volume requirement (at least 50% of 20-day avg)
            # Adjusted to catch more opportunities during moderate volume periods
            if volume_surge < 50:  # Below 50% = Too low volume, skip
                return None
            
            # VOLUME FILTER 2: Must have buying pressure (at least 50% green candles)
            # Balanced - ensures buyers at least equal sellers (not dominated by selling)
            if buying_pressure < 50:  # More selling than buying = skip
                return None
            
            # VOLUME FILTER 3: Volume should be accelerating OR at least stable
            # Allow more flexibility, reject only if volume dropping heavily (>-30%)
            if volume_acceleration < -30:  # Volume dying too fast = skip
                return None
            # === END VOLUME FILTERS ===
            
            # DEBUG: Uncomment to see stocks that pass volume filters
            # print(f"[PASS_VOL] {symbol_debug}: Vol={volume_surge:.1f}%, Buy={buying_pressure:.1f}%, Accel={volume_acceleration:.1f}%")
            
            # FILTER 1: Must be positive from open (already strong)
            current_change = ((current_price - open_price) / open_price) * 100
            if current_change <= 0.5:  # At least 0.5% positive
                return None
            
            # EARLY DETECTION: Look back only 10 minutes (10 candles)
            lookback_candles = min(10, len(data_subset))
            recent_data = data_subset.iloc[-lookback_candles:]
            
            # FILTER 2: Must be making NEW HIGH in recent period
            recent_high = float(recent_data['High'].max())
            current_high = float(data_subset.iloc[-1]['High'])
            
            # Current candle should be AT or NEAR the recent high (within 0.3%)
            distance_from_high = ((recent_high - current_price) / recent_high) * 100
            if distance_from_high > 0.3:  # Not at highs = no breakout
                return None
            
            # FILTER 3: QUICK acceleration check - last 3 minutes trending up
            last_3_candles = recent_data.iloc[-3:]
            last_3_closes = []
            for i in range(len(last_3_candles)):
                price = float(last_3_candles.iloc[i]['Close'])
                last_3_closes.append(price)
            
            # EARLY SIGNAL: Last candle should be highest of last 3 (momentum building)
            if last_3_closes[-1] < max(last_3_closes[:-1]):
                return None
            
            # FILTER 4: Consistent strength - count positive candles
            positive_candles = 0
            for i in range(len(recent_data)):
                close_price = float(recent_data.iloc[i]['Close'])
                pct = ((close_price - open_price) / open_price) * 100
                if pct > 0:
                    positive_candles += 1
            
            # EARLY DETECTION: At least 7 out of 10 candles positive (70% consistency - stricter!)
            if positive_candles < 7:
                return None
            
            # FILTER 5: QUICK breakout check - compare first 5 vs last 5 candles
            if len(recent_data) >= 10:
                mid_point = 5
                first_half_high = float(recent_data.iloc[:mid_point]['High'].max())
                last_half_high = float(recent_data.iloc[mid_point:]['High'].max())
            else:
                # If less than 10 candles, compare first half vs second half
                mid_point = len(recent_data) // 2
                first_half_high = float(recent_data.iloc[:mid_point]['High'].max())
                last_half_high = float(recent_data.iloc[mid_point:]['High'].max())
            
            # Last 5 minutes should be breaking above first 5 minutes (QUICK breakout)
            breakout_strength = ((last_half_high - first_half_high) / first_half_high) * 100
            if breakout_strength < 0.15:  # RELAXED: 0.15% breakout (faster detection)
                return None
            
            positive_duration = positive_candles * 1  # 1-min candles
            
            # Calculate metrics
            pct_change = ((current_price - open_price) / open_price) * 100
            high = float(data_subset['High'].max())
            low = float(data_subset['Low'].min())
            high_pct = ((high - open_price) / open_price) * 100
            low_pct = ((low - open_price) / open_price) * 100
            volume = int(data_subset['Volume'].sum())
            
            # Get breakout time (when second half started surging)
            breakout_time_utc = recent_data.index[mid_point]
            # Convert to IST (UTC + 5:30)
            breakout_time_ist = breakout_time_utc + pd.Timedelta(hours=5, minutes=30)
            breakout_time = breakout_time_ist.strftime('%I:%M %p')
            
            # Get symbol (handle both string and Series) - SIMPLIFIED
            symbol_val = str(data_subset.iloc[0]['Symbol'])
            
            # Get future prices (+1 hour and +2 hours) if available
            price_1hr = None
            pct_change_1hr = None
            price_2hr = None
            pct_change_2hr = None
            
            # +1 hour = 60 candles ahead (60 mins with 1-min data)
            future_idx_1hr = candle_index + 60
            if future_idx_1hr < len(full_data):
                price_1hr = float(full_data.iloc[future_idx_1hr]['Close'])
                pct_change_1hr = ((price_1hr - open_price) / open_price) * 100
            
            # +2 hours = 120 candles ahead (120 mins with 1-min data)
            future_idx_2hr = candle_index + 120
            if future_idx_2hr < len(full_data):
                price_2hr = float(full_data.iloc[future_idx_2hr]['Close'])
                pct_change_2hr = ((price_2hr - open_price) / open_price) * 100
            
            result = {
                'symbol': str(symbol_val),  # Ensure it's a string, not reference
                'price': round(float(current_price), 2),
                'pct_change': round(float(current_change), 2),
                'high': round(float(high), 2),
                'low': round(float(low), 2),
                'high_pct': round(float(high_pct), 2),
                'low_pct': round(float(low_pct), 2),
                'volume': int(volume),
                'breakout_strength': round(float(breakout_strength), 2),
                'breakout_time': str(breakout_time),
                'open_price': round(float(open_price), 2),
                # Volume analysis metrics
                'volume_surge': round(float(volume_surge), 1),  # % of 20-day avg (scaled)
                'buying_pressure': round(float(buying_pressure), 1),  # % green candles
                'volume_acceleration': round(float(volume_acceleration), 1),  # % increase
                'strength_score': int(strength_score),  # 0-100 prediction score
                'avg_volume_20d': int(avg_volume_20d_full)  # Full-day reference value
            }
            
            # Add future prices if available
            if price_1hr is not None:
                result['price_1hr'] = round(float(price_1hr), 2)
                result['pct_change_1hr'] = round(float(pct_change_1hr), 2)
            
            if price_2hr is not None:
                result['price_2hr'] = round(float(price_2hr), 2)
                result['pct_change_2hr'] = round(float(pct_change_2hr), 2)
            
            return result
            
        except Exception as e:
            # Silently skip stocks with errors
            return None
    
    def _scan_single_stock(self, symbol, date, time_str):
        """Scan a single stock (for parallel processing)"""
        try:
            data = self.get_stock_data(symbol, date)
            if data is not None:
                # DEBUG: Check data integrity and uniqueness
                first_open = float(data.iloc[0]['Open'])
                fetch_id = data.attrs.get('_fetch_id', 'NO_ID')
                df_memory_id = id(data)
                
                #  Only print if it passes - reduce noise
                # print(f"[DEBUG] {symbol} data fetched: First Open = Rs.{first_open:.2f}, Fetch ID = {fetch_id}, Memory ID = {df_memory_id}")
                
                # CRITICAL: Make a DEEP copy to prevent data sharing between threads
                data = data.copy(deep=True)
                
                # DEBUG: Check DataFrame ID BEFORE momentum check
                df_id_before = id(data)
                df_first_price_before = float(data.iloc[0]['Open'])
                
                result = self.check_momentum_at_time(data, time_str)
                if result:
                    # DEBUG DISABLED - Too verbose for PowerShell
                    # print(f"\n[DEBUG] ✅ {symbol} PASSED momentum check!")
                    
                    # CRITICAL: Make deep copy of result dict to prevent reference sharing
                    result_copy = {k: v for k, v in result.items()}  # Explicit copy
                    
                    # Verify the symbol matches (catch data corruption)
                    if result_copy.get('symbol') != symbol:
                        print(f"[ERROR] Symbol mismatch! Expected {symbol}, got {result_copy.get('symbol')}")
                        # Force correct symbol
                        result_copy['symbol'] = symbol
                        print(f"[FIX] Corrected symbol to {symbol}")
                return (True, result_copy if result else None)  # (data_fetched, result)
            return (False, None)
        except Exception as e:
            print(f"[ERROR] {symbol}: {str(e)[:100]}")
            return (False, None)
    
    def scan_at_time(self, date_str, time_str, max_workers=20):
        """
        Scan all stocks at specific date and time with PARALLEL PROCESSING
        
        Args:
            date_str: Date to scan (YYYY-MM-DD)
            time_str: Time to scan (HH:MM)
            max_workers: Number of parallel threads (default: 20 for 5-10x speedup)
        """
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d')
            results = []
            
            print(f"\n>>> Scanning {len(self.stocks)} stocks for {date_str} at {time_str}...")
            print(f">>> Using {max_workers} parallel threads for FAST processing")
            print(f"Looking for: BREAKOUT momentum - Strong stocks breaking higher\n")
            
            data_fetched = 0
            completed = 0
            
            # PARALLEL PROCESSING - Process multiple stocks simultaneously!
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # Submit all stocks to thread pool
                future_to_stock = {
                    executor.submit(self._scan_single_stock, symbol, date, time_str): symbol 
                    for symbol in self.stocks
                }
                
                # Collect results as they complete with progress
                total = len(future_to_stock)
                for future in as_completed(future_to_stock):
                    completed += 1
                    fetched, result = future.result()
                    
                    if fetched:
                        data_fetched += 1
                    if result:
                        results.append(result)
                    
                    # Progress indicator every 50 stocks
                    if completed % 50 == 0 or completed == total:
                        print(f">>> Progress: {completed}/{total} stocks ({int(completed/total*100)}%)")
            
            print(f"\n✅ Data fetched for {data_fetched}/{len(self.stocks)} stocks")
            print(f"✅ Found {len(results)} stocks with momentum\n")
            
            # Show data source statistics
            print(self.data_fetcher.get_stats())
            
            # Sort by percentage change
            results.sort(key=lambda x: x['pct_change'], reverse=True)
            
            return results
            
        except Exception as e:
            print(f"Error scanning: {e}")
            return []

# Flask API
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

scanner = MomentumScanner()

@app.route('/')
def index():
    return render_template('momentum_dashboard.html')

@app.route('/api/scan', methods=['POST'])
def scan():
    """Scan stocks at specific date and time"""
    try:
        data = request.json
        date = data.get('date', '2025-10-17')
        time = data.get('time', '11:00')
        
        results = scanner.scan_at_time(date, time)
        
        return jsonify({
            'success': True,
            'date': date,
            'time': time,
            'total_stocks': len(results),
            'results': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("=" * 80)
    print("MOMENTUM SCANNER - Web Dashboard with DUAL-SOURCE Data")
    print("=" * 80)
    print("📊 Data Sources:")
    print("   1️⃣ NSEPython (Real-time NSE data)")
    print("   2️⃣ Yahoo Finance (Fallback)")
    print("-" * 80)
    print("Starting server on http://localhost:5000")
    print("Open your browser and select date/time to scan!")
    print("=" * 80)
    app.run(debug=False, port=5000)

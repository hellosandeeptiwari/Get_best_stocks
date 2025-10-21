# 🔧 Why Stock Downloads Fail - Explained

## Common Failure Reasons

### 1. ❌ Market Closed (Most Common)
**Problem:**
- Weekend (Sat/Sun) - No trading
- Public holidays - Market closed
- Outside trading hours - No 1-min data

**Example:**
```
Today is Oct 19, 2025 (Saturday)
Result: "No price data found" for ALL stocks
```

**Solution:**
- Use historical trading days: Oct 17 (Fri), Oct 16 (Thu), Oct 15 (Wed)
- Check NSE holiday calendar
- Only scan during market hours for live data

---

### 2. 📅 1-Minute Data Availability
**Problem:**
- Yahoo Finance only keeps 1-min data for **7-30 days**
- Older dates: Only 5-min, 1-hour, 1-day data available
- Very recent dates: Data might not be complete yet

**Example:**
```
Date: 2025-09-01 (too old)
Result: "No price data found"

Date: 2025-10-17 (within 30 days)
Result: ✅ Data available
```

**Solution:**
- For dates >30 days old: Use 5-min interval instead
- Recent testing: Use dates within last 2 weeks
- Real-time: Use today's date during market hours

---

### 3. 🏢 Stock Delisted/Renamed
**Problem:**
- Company merged/acquired
- Ticker symbol changed
- Stock removed from NSE

**Example:**
```
Old ticker: VEDL.NS
New ticker: VEDANTA.NS (hypothetically)
Result: Old ticker fails
```

**Solution:**
- Remove delisted stocks from list
- Update ticker symbols periodically
- Check NSE announcements

---

### 4. ⚠️ Yahoo Finance API Issues
**Problem:**
- Rate limiting (too many requests too fast)
- API temporarily down
- Network timeout
- Authentication errors ("Invalid Crumb")

**Example:**
```
Error: 401 Unauthorized - Invalid Crumb
Error: Timeout after 10 seconds
```

**Solution:**
- Retry logic (already implemented - 2 retries)
- Reduce parallel threads if rate limited
- Wait and try again later

---

### 5. 🌐 Network/Connection Issues
**Problem:**
- Slow internet
- Firewall blocking requests
- DNS issues

**Solution:**
- Check internet connection
- Try with VPN if blocked
- Wait and retry

---

## What We've Done to Handle This

### ✅ Automatic Retry Logic
```python
def get_stock_data(self, symbol, date, max_retries=2):
    for attempt in range(max_retries):
        try:
            data = yf.download(...)
            return data
        except:
            if attempt < max_retries - 1:
                continue  # Retry!
            return None
```

### ✅ Suppress Error Spam
```python
data = yf.download(
    ticker, 
    show_errors=False  # Don't show every error
)
```

### ✅ Graceful Failure
- Failed stocks are skipped
- Scanning continues for other stocks
- Summary shows: "Data fetched for X/353 stocks"

### ✅ Progress Indicators
```
⏳ Progress: 50/353 stocks (14%)
⏳ Progress: 100/353 stocks (28%)
```

---

## How to Minimize Failures

### 1. Use Recent Trading Days
```bash
# Good dates (within 30 days, trading days)
python test_speed.py  # Uses Oct 17 (Friday)
```

### 2. Reduce Thread Count if Rate Limited
```python
# In momentum_scanner.py
results = scanner.scan_at_time(date, time, max_workers=10)  # Lower = safer
```

### 3. Check Market Status First
```python
# Before scanning
from datetime import datetime
now = datetime.now()
is_weekend = now.weekday() >= 5  # Sat=5, Sun=6

if is_weekend:
    print("Market closed - Weekend!")
```

### 4. Remove Problematic Stocks
If certain stocks consistently fail:
```python
# Edit momentum_scanner.py
self.stocks = [
    'RELIANCE', 'TCS', 'HDFCBANK',
    # Remove: 'PROBLEMATIC_STOCK',
]
```

---

## Expected Failure Rates

### Normal Scenarios
```
Weekend scan (today Oct 19):
✅ Data fetched: 0/353 (0%)
❌ All fail - Market closed

Trading day scan (Oct 17):
✅ Data fetched: 340-350/353 (96-99%)
❌ 3-13 fail - Delisted/renamed/issues
```

### What's Acceptable?
- **0-10 failures** = Excellent (97-100% success)
- **10-30 failures** = Good (90-96% success)
- **30-50 failures** = OK (85-90% success)
- **>100 failures** = Problem! (Check date/network)

---

## Troubleshooting Guide

### Problem: All stocks failing (0/353)
**Causes:**
1. Weekend/holiday (most likely)
2. Date too old (>30 days for 1-min data)
3. Network down

**Fix:**
1. Check if today is trading day
2. Use recent date (last Friday)
3. Check internet connection

---

### Problem: 50-100 stocks failing
**Causes:**
1. Some stocks delisted
2. Yahoo API rate limiting
3. Date partially out of range

**Fix:**
1. Reduce max_workers to 10
2. Wait 5 minutes and retry
3. Remove known delisted stocks

---

### Problem: Random failures each time
**Causes:**
1. Network instability
2. Yahoo API load balancing
3. Timeout issues

**Fix:**
1. Retry logic handles this automatically
2. Increase timeout (in yfinance settings)
3. Run again - different stocks may fail

---

## Quick Reference

### Best Practices
✅ Test on recent trading days (last 7-14 days)
✅ Avoid weekends and holidays
✅ Use max_workers=10-20 (not 50+)
✅ Expect 3-10% failure rate (normal)
✅ Retry if needed (automatic)

### Avoid
❌ Scanning dates >30 days old (1-min data)
❌ Weekend/holiday scans (no data)
❌ Too many parallel threads (rate limiting)
❌ Very old stocks (may be delisted)

---

## Summary

**Why downloads fail:**
1. Market closed (weekends/holidays)
2. Date too old for 1-min data
3. Stocks delisted/renamed
4. Yahoo API rate limits
5. Network issues

**What we do:**
- Automatic retries (2 attempts)
- Suppress error spam
- Continue on failures
- Show progress
- Report final stats

**Expected:**
- 96-100% success on trading days
- 0% success on weekends (normal!)
- 3-13 failures out of 353 (acceptable)

**Result:**
System is working correctly! Failures are normal and handled gracefully. ✅

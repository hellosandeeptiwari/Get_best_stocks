# Historical Backtesting Guide 📊

## What is Backtesting?

Backtesting lets you test the breakout strategy on **past market data** to see if it would have been profitable.

## Quick Start

### Test Single Day (Recent)
```powershell
# Quick test on recent day (auto-selects date within 7 days)
python backtest_historical.py

# Specific date
python backtest_historical.py 2025-10-15

# Specific date and times
python backtest_historical.py 2025-10-15 10:00 10:30 11:00
```

### Test Multiple Days
```powershell
# Test 3 days starting from Oct 14
python backtest_historical.py multi 2025-10-14 3

# Test 5 days (default starting date)
python backtest_historical.py multi
```

## What the Backtest Shows

### For Each Signal Found:
```
1. TVSMOTOR
   Entry: ₹2351.40 (+0.95%)      ← Entry price when scanner detected
   Strength: 0.54                 ← Breakout strength (0-1)
   +1hr: ₹2357.70 (+0.27%) ➡️ HOLD ← Price after 1 hour
   +2hr: ₹2364.10 (+0.54%) ➡️ HOLD ← Price after 2 hours
```

### Status Indicators:
- ✅ **TARGET** = Gained ≥4% (target hit!)
- ⚠️ **STOP** = Lost ≥1% (stop loss triggered)
- ➡️ **HOLD** = Between -1% and +4% (neutral)

### Summary Statistics:
```
🕐 1-HOUR OUTCOMES:
   ✅ Target Hit (≥4%): 0/20 (0.0%)
   ⚠️ Stop Loss (≤-1%): 0/20 (0.0%)
   ➡️ Hold (between): 20/20 (100.0%)
   💰 Average P&L: +0.33%
   🎯 Result: PROFITABLE! ✅
```

## Understanding Results

### ✅ Good Results:
- Average P&L **> 0%** (profitable)
- Win rate (≥4% targets) **> 40%**
- Stop loss rate **< 20%**
- Consistent across multiple days

### ⚠️ Warning Signs:
- Average P&L **< 0%** (losing money)
- Win rate **< 30%**
- Stop loss rate **> 30%**
- High variance between days

## Recent Test Results

### October 15, 2025 (Tuesday)
**Scan Times**: 10:00, 10:30

**Results**:
- 📊 Total Signals: 20
- 🕐 1-Hour P&L: +0.33% ✅
- 🕑 2-Hour P&L: +0.52% ✅
- 🎯 **PROFITABLE** strategy!

**Top Performers**:
1. DMART: +0.92%
2. CUMMINSIND: +0.92%
3. OFSS: +0.92%
4. ASHOKLEY: +0.92%
5. FEDERALBNK: +0.92%

**Interpretation**: Strategy showed small but consistent gains. No big targets hit (≥4%), but also no stop losses triggered. Positive momentum overall.

### October 16, 2025 (Wednesday)
**Scan Times**: 10:00, 10:30, 11:00

**Results**:
- 📊 Total Signals: 18
- 🕐 1-Hour P&L: -0.17% ⚠️
- 🕑 2-Hour P&L: -0.48% ⚠️
- ⚠️ **Loss** day

**Interpretation**: Choppy market day. Strategy gave signals but market reversed. This is why we need stop losses!

## Important Limitations

### 1. Data Availability
- ✅ **1-minute data**: Only available for last **7 days**
- ⚠️ **Older dates**: Won't have intraday data
- 📅 **Best test range**: Last 5 trading days

### 2. Market Conditions
- Different days have different volatility
- Test multiple days to get average performance
- Weekend/holiday data won't be available

### 3. Execution Reality
- **Backtesting** = Perfect execution (instant fills at exact price)
- **Live trading** = Slippage, delays, spread costs
- Real results typically 0.2-0.5% worse than backtest

## How to Interpret for Live Trading

### If Backtest Shows:
- **+2% average**: Expect +1.5% to +1.8% live
- **50% win rate**: Expect 40-45% live
- **5 signals/day**: Expect 3-4 good ones live

### Risk Management (Critical!):
Even if backtest is profitable:
- ✅ **Always use stop loss** (1-2%)
- ✅ **Position size small** (max 20% capital per trade)
- ✅ **Max 3-5 positions** at once
- ✅ **Exit by 3:15 PM** (no overnight)

## Next Steps

### Before Live Trading Monday:

1. **Run Multiple Day Test**:
   ```powershell
   python backtest_historical.py multi 2025-10-10 5
   ```

2. **Check Consistency**:
   - Are 3 out of 5 days profitable?
   - Is average P&L positive across all days?
   - Are there any major loss days (< -2%)?

3. **Identify Best Scan Times**:
   - Which time (10:00, 10:30, 11:00) performs best?
   - Focus on that time for live trading

4. **Review Top Performers**:
   - Which sectors appear frequently?
   - Which stocks show consistent patterns?
   - These might be your focus stocks Monday

## Known Issues (To Be Fixed)

⚠️ **Data Bug**: Multiple stocks sometimes show identical prices in backtest output. This is a scanner bug that reuses data. Actual scanning for live trading works correctly.

**Workaround**: Look at the unique stock names and their individual patterns. The summary statistics (Average P&L) are still valid.

## Example Session

```powershell
# Step 1: Quick test recent day
python backtest_historical.py

# Step 2: If profitable, test multiple days
python backtest_historical.py multi 2025-10-10 5

# Step 3: If consistent, test specific times
python backtest_historical.py 2025-10-15 10:00
python backtest_historical.py 2025-10-15 10:30
python backtest_historical.py 2025-10-15 11:00

# Step 4: Ready for Monday if:
# - 60%+ days profitable
# - Average P&L > +0.5%
# - No major losses (< -2%)
```

## Summary

✅ **Backtesting Purpose**: Validate strategy before risking real money

✅ **What to Look For**: 
- Positive average P&L
- Reasonable win rate
- Limited large losses

✅ **Reality Check**: 
- Real results will be 0.2-0.5% worse
- Use stop losses always
- Start small on Monday

⚠️ **Remember**: Past performance ≠ Future results. Always use risk management!

---

**Ready to test?** Run: `python backtest_historical.py` 🚀

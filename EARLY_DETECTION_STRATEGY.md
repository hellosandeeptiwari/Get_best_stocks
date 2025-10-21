# ⚡ Early Detection Strategy

## Problem Identified
- **Breakout Started**: 10:16 AM (ASIANPAINT)
- **Scanner Caught It**: 11:00 AM (44 minutes late!)
- **User Target**: Catch at ~10:22 AM (6 minutes after start)

## Root Cause
The old strategy required:
- 30-minute lookback window (30 candles)
- 20 out of 30 positive candles (66%)
- Too much confirmation = TOO SLOW

## New Early Detection Strategy

### Key Changes
1. **10-Minute Window** (not 30!)
   - Only need 10 candles of history
   - Can detect breakouts MUCH faster
   - Less waiting, quicker entry

2. **Stricter Consistency** (70% instead of 66%)
   - Need 7 out of 10 positive candles
   - Higher quality signals
   - Fewer false positives

3. **Last 3 Minutes Trending UP**
   - Current price must be highest of last 3 candles
   - Momentum building RIGHT NOW
   - Immediate acceleration check

4. **Quick Breakout Pattern**
   - Compare first 5 mins vs last 5 mins
   - Last 5 must break above first 5
   - Only need 0.15% breakout (relaxed for speed)

### Expected Results

**Old Strategy:**
```
10:16 AM - Breakout starts
10:30 AM - Need 30 candles
11:00 AM - Finally detected (44 mins late!)
```

**New Strategy:**
```
10:16 AM - Breakout starts
10:26 AM - Have 10 candles
10:26 AM - DETECTED! (10 mins after start)
```

### Trade-offs

**Pros:**
- ✅ Catch breakouts 5-10 minutes after they start
- ✅ Much earlier entry = Better prices
- ✅ Still strict (70% positive candles)
- ✅ Quick momentum check (last 3 candles)

**Cons:**
- ⚠️ Slightly more false signals (less confirmation time)
- ⚠️ Need to monitor quickly (opportunities move fast)
- ⚠️ May catch some that fail (use stop losses!)

### How to Use

1. **Early Morning Scans** (9:50-10:30 AM)
   - Most breakouts happen here
   - Fresh momentum from market open

2. **Quick Time Intervals**
   - Use 10:00, 10:15, 10:30, 10:45 presets
   - Scan every 15 minutes for new breakouts

3. **Fast Entry**
   - When you see a signal, ACT FAST
   - Stock is already moving
   - Use stop losses (exit if momentum breaks)

4. **Exit Within 30-60 Minutes**
   - Professional traders exit quickly
   - Don't hold for hours
   - Take profits at 1-2% gains

### Testing Recommendation

Test on historical data:
- Try 10:20 AM scan (should catch ASIANPAINT)
- Try 10:30 AM scan (slightly later)
- Compare with old 11:00 AM scan

See which timing gives best entry prices!

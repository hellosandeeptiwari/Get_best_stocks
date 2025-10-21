"""
Simple Backtest - Test the threading fix
"""
from momentum_scanner import MomentumScanner
import sys

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python backtest_simple.py DATE TIME")
        print("Example: python backtest_simple.py 2025-10-15 10:00")
        sys.exit(1)
    
    date = sys.argv[1]
    time = sys.argv[2]
    
    print("=" * 80)
    print(f"BACKTESTING: {date} at {time}")
    print("=" * 80)
    
    scanner = MomentumScanner()
    results = scanner.scan_at_time(date, time)
    
    print(f"\nFound {len(results)} breakout signals")
    
    if results:
        print("\nTop 10 Signals (Sorted by Strength Score):")
        print("=" * 120)
        print(f"{'#':<3} {'Symbol':<15} {'Price':>8} {'Change':>7} {'Score':>6} {'Vol Surge':>10} {'Buying%':>8} {'Vol Accel':>10} {'Breakout':>10}")
        print("=" * 120)
        
        # Sort by strength score (highest first)
        sorted_results = sorted(results, key=lambda x: x.get('strength_score', 0), reverse=True)
        
        for i, signal in enumerate(sorted_results[:10], 1):
            symbol = signal['symbol']
            price = signal['price']
            change = signal['pct_change']
            score = signal.get('strength_score', 0)
            vol_surge = signal.get('volume_surge', 0)
            buying = signal.get('buying_pressure', 0)
            vol_accel = signal.get('volume_acceleration', 0)
            breakout_time = signal.get('breakout_time', 'N/A')
            
            # Color code based on score
            if score >= 70:
                quality = "STRONG"
            elif score >= 50:
                quality = "GOOD"
            else:
                quality = "WEAK"
            
            print(f"{i:<3} {symbol:<15} Rs.{price:>6.2f} +{change:>5.2f}% {score:>4}/100 {vol_surge:>8.1f}% {buying:>6.1f}% {vol_accel:>8.1f}% {breakout_time:>10}")
        
        print("=" * 120)
        print("\nLegend:")
        print("  Score:     0-100 (Higher = Better quality breakout)")
        print("  Vol Surge: Volume vs 20-day average (>200% = Strong)")
        print("  Buying%:   Green candle volume % (>70% = Strong buying)")
        print("  Vol Accel: Recent volume acceleration (>50% = Accelerating fast)")
        print("\nStrength Score Interpretation:")
        print("  70-100: STRONG - High probability of continued upside")
        print("  50-69:  GOOD - Decent setup, monitor closely")
        print("  0-49:   WEAK - Low conviction, risky")
        
        # Show future performance if available
        if any('price_1hr' in s for s in sorted_results[:10]):
            print("\n" + "=" * 120)
            print("FUTURE PERFORMANCE (Backtest Validation):")
            print("=" * 120)
            print(f"{'#':<3} {'Symbol':<15} {'Entry':>8} {'+1hr':>8} {'+1hr %':>8} {'+2hr':>8} {'+2hr %':>8} {'Score':>6} {'Result':<10}")
            print("=" * 120)
            
            for i, signal in enumerate(sorted_results[:10], 1):
                if 'price_1hr' in signal:
                    symbol = signal['symbol']
                    entry = signal['price']
                    price_1hr = signal.get('price_1hr', 0)
                    pct_1hr = signal.get('pct_change_1hr', 0)
                    price_2hr = signal.get('price_2hr', 0)
                    pct_2hr = signal.get('pct_change_2hr', 0)
                    score = signal.get('strength_score', 0)
                    
                    # Determine result
                    if pct_1hr > 2.0 or pct_2hr > 2.0:
                        result = "PROFIT"
                    elif pct_1hr > 0 and pct_2hr > 0:
                        result = "Small Gain"
                    else:
                        result = "Loss"
                    
                    print(f"{i:<3} {symbol:<15} Rs.{entry:>6.2f} Rs.{price_1hr:>6.2f} +{pct_1hr:>6.2f}% Rs.{price_2hr:>6.2f} +{pct_2hr:>6.2f}% {score:>4}/100 {result:<10}")
            
            print("=" * 120)

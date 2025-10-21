"""
REAL-TIME Breakout Scanner
Automatically scans every 5 minutes during market hours and alerts you!
OPTIMIZED with parallel processing for FAST scanning!
"""

from momentum_scanner import MomentumScanner
from datetime import datetime, time
import time as time_module
import os
import platform

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if platform.system() == 'Windows' else 'clear')

def play_alert():
    """Play alert sound (Windows)"""
    if platform.system() == 'Windows':
        try:
            import winsound
            winsound.Beep(1000, 500)  # 1000 Hz for 500ms
        except:
            print('\a')  # Fallback beep
    else:
        print('\a')  # Terminal beep

def print_banner():
    """Print fancy banner"""
    print("=" * 80)
    print(" " * 20 + "🚀 REAL-TIME BREAKOUT SCANNER 🚀")
    print(" " * 25 + "⚡ FAST MODE ENABLED ⚡")
    print("=" * 80)
    print()

def is_market_open():
    """Check if market is currently open"""
    now = datetime.now()
    current_time = now.time()
    
    # Market hours: 9:15 AM to 3:30 PM IST, Monday-Friday
    market_start = time(9, 15)
    market_end = time(15, 30)
    
    is_weekday = now.weekday() < 5  # 0-4 are Mon-Fri
    is_trading_hours = market_start <= current_time <= market_end
    
    return is_weekday and is_trading_hours

def format_time_remaining(seconds):
    """Format seconds into human readable time"""
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes}m {secs}s"

def run_realtime_scanner(scan_interval_minutes=5):
    """
    Run scanner in real-time mode
    
    Args:
        scan_interval_minutes: How often to scan (default: 5 minutes)
    """
    scanner = MomentumScanner()
    last_results = []
    scan_count = 0
    
    print_banner()
    print(f"⚙️  Scan Interval: Every {scan_interval_minutes} minutes")
    print(f"📊 Stocks Monitored: {len(scanner.stocks)}")
    print(f"⏰ Market Hours: 9:15 AM - 3:30 PM IST")
    print()
    
    while True:
        try:
            now = datetime.now()
            
            # Check if market is open
            if not is_market_open():
                print(f"\n⏸️  Market CLOSED - Waiting... ({now.strftime('%I:%M:%S %p')})")
                print("   Market opens at 9:15 AM on weekdays")
                time_module.sleep(60)  # Check every minute
                continue
            
            # Get current date and time
            date_str = now.strftime('%Y-%m-%d')
            time_str = now.strftime('%H:%M')
            
            # Wait until we have enough data (at least 10 minutes after market open)
            market_start_time = datetime.combine(now.date(), time(9, 45))
            minutes_since_open = (now - market_start_time).total_seconds() / 60
            
            if minutes_since_open < 10:
                wait_minutes = int(10 - minutes_since_open) + 1
                print(f"\n⏳ Waiting for market data... (Need 10 mins, wait {wait_minutes} more)")
                time_module.sleep(60)
                continue
            
            # Run scan
            clear_screen()
            print_banner()
            
            scan_count += 1
            print(f"🔄 Scan #{scan_count} at {now.strftime('%I:%M:%S %p')}")
            print("=" * 80)
            
            results = scanner.scan_at_time(date_str, time_str)
            
            # Check for NEW breakouts (not in last scan)
            new_breakouts = []
            if last_results:
                last_symbols = {r['symbol'] for r in last_results}
                new_breakouts = [r for r in results if r['symbol'] not in last_symbols]
            else:
                new_breakouts = results  # First scan, all are "new"
            
            # Display results
            if new_breakouts:
                print(f"\n🔥 NEW BREAKOUTS DETECTED: {len(new_breakouts)}")
                print("=" * 80)
                
                for i, stock in enumerate(new_breakouts[:10], 1):  # Show top 10
                    print(f"\n{i}. {stock['symbol']}")
                    print(f"   💰 Price: ₹{stock['price']}")
                    print(f"   📈 Change: +{stock['pct_change']:.2f}%")
                    print(f"   🔥 Breakout Strength: {stock['breakout_strength']:.2f}%")
                    print(f"   ⏰ Breakout Time: {stock['breakout_time']}")
                    print(f"   📊 Volume: {stock['volume']:,}")
                
                # Play alert for new breakouts
                play_alert()
                
            elif results:
                print(f"\n📊 Tracking {len(results)} breakouts (no new ones this scan)")
                
            else:
                print(f"\n😴 No breakouts detected yet")
            
            # Store current results for next comparison
            last_results = results
            
            # Show all tracked stocks
            if results:
                print(f"\n" + "=" * 80)
                print(f"📋 ALL TRACKED BREAKOUTS ({len(results)} total):")
                print("=" * 80)
                for stock in results[:20]:  # Top 20
                    print(f"   {stock['symbol']:15} +{stock['pct_change']:5.2f}%   ₹{stock['price']:8.2f}   {stock['breakout_time']}")
            
            # Countdown to next scan
            print(f"\n" + "=" * 80)
            print(f"⏭️  Next scan in {scan_interval_minutes} minutes...")
            print("   Press Ctrl+C to stop")
            print("=" * 80)
            
            # Wait with countdown
            wait_seconds = scan_interval_minutes * 60
            for remaining in range(wait_seconds, 0, -10):
                print(f"\r⏳ {format_time_remaining(remaining)} remaining...", end='', flush=True)
                time_module.sleep(10)
            
            print()  # New line after countdown
            
        except KeyboardInterrupt:
            print(f"\n\n👋 Scanner stopped by user")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print(f"   Retrying in 60 seconds...")
            time_module.sleep(60)

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("REAL-TIME BREAKOUT SCANNER")
    print("=" * 80)
    print()
    print("This scanner will:")
    print("  1. Run automatically every 5 minutes during market hours")
    print("  2. Alert you when NEW breakouts are detected (beep sound)")
    print("  3. Track all breakouts throughout the day")
    print("  4. Pause when market is closed")
    print()
    
    choice = input("Start real-time scanning? (y/n): ")
    
    if choice.lower() == 'y':
        run_realtime_scanner(scan_interval_minutes=5)
    else:
        print("\n👋 Scanner not started")

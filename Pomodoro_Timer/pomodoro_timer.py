#!/usr/bin/env python3
"""
Pomodoro Timer - A simple, usable timer for work sessions and breaks
"""

import argparse
import csv
import datetime
import time
import sys
import os


def send_notification(title, message):
    """Send desktop notification with fallback to print"""
    try:
        from plyer import notification
        notification.notify(
            title=title,
            message=message,
            timeout=5
        )
    except ImportError:
        print(f"\n{'='*50}")
        print(f"  {title}")
        print(f"  {message}")
        print(f"{'='*50}\n")


def log_session(start_time, end_time, session_type, duration_minutes):
    """Log session to sessions.csv"""
    csv_file = "sessions.csv"
    file_exists = os.path.exists(csv_file)
    
    with open(csv_file, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(['Start', 'End', 'Type', 'Duration (min)'])
        
        writer.writerow([
            start_time.strftime('%Y-%m-%d %H:%M:%S'),
            end_time.strftime('%Y-%m-%d %H:%M:%S'),
            session_type,
            round(duration_minutes, 2)
        ])


def run_timer(duration_minutes, session_type):
    """Run the timer for the specified duration"""
    duration_seconds = int(duration_minutes * 60)
    start_time = datetime.datetime.now()
    
    print(f"\n{'='*50}")
    print(f"  Starting {session_type} timer ({duration_minutes} min)")
    print(f"  Started at: {start_time.strftime('%H:%M:%S')}")
    print(f"{'='*50}\n")
    
    for remaining in range(duration_seconds, -1, -1):
        minutes, seconds = divmod(remaining, 60)
        hours, minutes = divmod(minutes, 60)
        
        # Display progress bar with fixed width to prevent text from shifting
        progress = (duration_seconds - remaining) / duration_seconds if duration_seconds > 0 else 0
        bar_length = 30
        filled = int(bar_length * progress)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        # Fixed-width format to prevent movement
        time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        percent_str = f"{progress*100:5.1f}%"
        
        # Clear line and print with fixed spacing
        line = f"\r  [{bar}]  {time_str} remaining  ({percent_str})  "
        print(line + " " * (80 - len(line)), end='', flush=True)
        
        time.sleep(1)
    
    print("\n")
    
    end_time = datetime.datetime.now()
    duration_actual = (end_time - start_time).total_seconds() / 60
    
    # Send notification
    send_notification(
        f"{session_type.capitalize()} Complete!",
        f"Your {duration_minutes}-minute {session_type} is finished."
    )
    
    # Log session
    log_session(start_time, end_time, session_type, duration_actual)
    
    print(f"{'='*50}")
    print(f"  {session_type.capitalize()} completed!")
    print(f"  Ended at: {end_time.strftime('%H:%M:%S')}")
    print(f"  Duration: {duration_actual:.2f} minutes")
    print(f"{'='*50}\n")


def show_summary():
    """Display summary of logged sessions"""
    csv_file = "sessions.csv"
    
    if not os.path.exists(csv_file):
        print("No sessions logged yet.")
        return
    
    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        sessions = list(reader)
    
    if not sessions:
        print("No sessions logged yet.")
        return
    
    # Calculate statistics
    work_total = sum(float(s['Duration (min)']) for s in sessions if s['Type'].lower() == 'work')
    break_total = sum(float(s['Duration (min)']) for s in sessions if s['Type'].lower() == 'break')
    work_count = sum(1 for s in sessions if s['Type'].lower() == 'work')
    break_count = sum(1 for s in sessions if s['Type'].lower() == 'break')
    
    print(f"\n{'='*50}")
    print("  POMODORO SUMMARY")
    print(f"{'='*50}")
    print(f"  Work sessions: {work_count}")
    print(f"  Work time: {work_total:.2f} minutes ({work_total/60:.2f} hours)")
    print(f"  Break sessions: {break_count}")
    print(f"  Break time: {break_total:.2f} minutes ({break_total/60:.2f} hours)")
    print(f"  Total sessions: {len(sessions)}")
    print(f"  Total time: {work_total + break_total:.2f} minutes ({(work_total + break_total)/60:.2f} hours)")
    print(f"{'='*50}\n")
    
    print("  Recent sessions:")
    print(f"{'='*50}")
    for session in sessions[-10:]:  # Show last 10 sessions
        print(f"  {session['Start']} - {session['Type']:5s} - {session['Duration (min)']:6s} min")
    print(f"{'='*50}\n")


def main():
    parser = argparse.ArgumentParser(
        description='Pomodoro Timer - A simple timer for work sessions and breaks',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        'mode',
        choices=['work', 'break'],
        help='Timer mode: "work" for work session (25 min) or "break" for break (5 min)'
    )
    
    parser.add_argument(
        '--minutes',
        type=float,
        help='Override default duration in minutes (useful for quick testing)'
    )
    
    parser.add_argument(
        '--summary',
        action='store_true',
        help='Show summary of all logged sessions'
    )
    
    args = parser.parse_args()
    
    if args.summary:
        show_summary()
        return
    
    # Set default durations
    if args.mode == 'work':
        default_duration = 25
    else:  # break
        default_duration = 5
    
    duration = args.minutes if args.minutes is not None else default_duration
    
    run_timer(duration, args.mode)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTimer cancelled by user.")
        sys.exit(0)

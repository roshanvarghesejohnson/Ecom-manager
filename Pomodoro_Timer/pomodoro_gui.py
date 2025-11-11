#!/usr/bin/env python3
"""
Pomodoro Timer GUI - A beautiful desktop application for work sessions and breaks
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import datetime
import csv
import os
import sys


class PomodoroApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🍅 Pomodoro Timer")
        self.root.geometry("500x600")
        self.root.resizable(False, False)
        
        # Timer state
        self.is_running = False
        self.is_paused = False
        self.remaining_seconds = 0
        self.total_seconds = 0
        self.session_type = "work"
        self.start_time = None
        
        # Setup UI
        self.setup_ui()
        
        # Load CSV file if it exists
        self.csv_file = "sessions.csv"
        
        # Center window
        self.center_window()
    
    def center_window(self):
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        """Setup the user interface"""
        # Main container
        main_frame = tk.Frame(self.root, bg='#2C3E50', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="🍅 Pomodoro Timer",
            font=('Helvetica', 28, 'bold'),
            bg='#2C3E50',
            fg='#ECF0F1'
        )
        title_label.pack(pady=(0, 30))
        
        # Timer display
        self.timer_label = tk.Label(
            main_frame,
            text="00:00",
            font=('Helvetica', 72, 'bold'),
            bg='#2C3E50',
            fg='#3498DB'
        )
        self.timer_label.pack(pady=20)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            main_frame,
            variable=self.progress_var,
            maximum=100,
            length=400,
            mode='determinate'
        )
        self.progress_bar.pack(pady=10)
        
        # Status label
        self.status_label = tk.Label(
            main_frame,
            text="Ready to start",
            font=('Helvetica', 14),
            bg='#2C3E50',
            fg='#95A5A6'
        )
        self.status_label.pack(pady=10)
        
        # Session type buttons
        button_frame = tk.Frame(main_frame, bg='#2C3E50')
        button_frame.pack(pady=20)
        
        self.work_btn = tk.Button(
            button_frame,
            text="⏱️  Work (25 min)",
            font=('Helvetica', 12),
            bg='#E74C3C',
            fg='white',
            activebackground='#C0392B',
            activeforeground='white',
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor='hand2',
            command=lambda: self.set_session_type('work')
        )
        self.work_btn.pack(side=tk.LEFT, padx=5)
        
        self.break_btn = tk.Button(
            button_frame,
            text="☕ Break (5 min)",
            font=('Helvetica', 12),
            bg='#3498DB',
            fg='white',
            activebackground='#2980B9',
            activeforeground='white',
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor='hand2',
            command=lambda: self.set_session_type('break')
        )
        self.break_btn.pack(side=tk.LEFT, padx=5)
        
        # Control buttons
        control_frame = tk.Frame(main_frame, bg='#2C3E50')
        control_frame.pack(pady=20)
        
        self.start_btn = tk.Button(
            control_frame,
            text="▶ Start",
            font=('Helvetica', 14, 'bold'),
            bg='#27AE60',
            fg='white',
            activebackground='#229954',
            activeforeground='white',
            relief=tk.FLAT,
            padx=30,
            pady=12,
            cursor='hand2',
            command=self.start_timer
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.pause_btn = tk.Button(
            control_frame,
            text="⏸ Pause",
            font=('Helvetica', 14, 'bold'),
            bg='#F39C12',
            fg='white',
            activebackground='#E67E22',
            activeforeground='white',
            relief=tk.FLAT,
            padx=30,
            pady=12,
            cursor='hand2',
            command=self.pause_timer,
            state=tk.DISABLED
        )
        self.pause_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = tk.Button(
            control_frame,
            text="⏹ Stop",
            font=('Helvetica', 14, 'bold'),
            bg='#E74C3C',
            fg='white',
            activebackground='#C0392B',
            activeforeground='white',
            relief=tk.FLAT,
            padx=30,
            pady=12,
            cursor='hand2',
            command=self.stop_timer,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
        # Stats button
        stats_btn = tk.Button(
            main_frame,
            text="📊 View Statistics",
            font=('Helvetica', 10),
            bg='#34495E',
            fg='white',
            activebackground='#2C3E50',
            activeforeground='white',
            relief=tk.FLAT,
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.show_statistics
        )
        stats_btn.pack(pady=10)
        
        # Default to work session
        self.set_session_type('work')
    
    def set_session_type(self, session_type):
        """Set the session type and update button states"""
        self.session_type = session_type
        if session_type == 'work':
            self.work_btn.config(bg='#E74C3C', state=tk.DISABLED)
            self.break_btn.config(bg='#7F8C8D', state=tk.NORMAL)
        else:
            self.break_btn.config(bg='#3498DB', state=tk.DISABLED)
            self.work_btn.config(bg='#7F8C8D', state=tk.NORMAL)
        
        if not self.is_running:
            if session_type == 'work':
                duration = 25
            else:
                duration = 5
            self.remaining_seconds = duration * 60
            self.total_seconds = duration * 60
            self.update_display()
            self.status_label.config(text=f"Ready for {session_type} session")
    
    def start_timer(self):
        """Start the timer"""
        if not self.is_running:
            self.is_running = True
            self.is_paused = False
            self.start_btn.config(state=tk.DISABLED)
            self.pause_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.NORMAL)
            
            if self.session_type == 'work':
                self.work_btn.config(state=tk.DISABLED)
            else:
                self.break_btn.config(state=tk.DISABLED)
            
            self.start_time = datetime.datetime.now()
            self.status_label.config(text=f"{self.session_type.capitalize()} session in progress...")
            self.run_timer()
        elif self.is_paused:
            self.is_paused = False
            self.pause_btn.config(text="⏸ Pause")
            self.run_timer()
    
    def pause_timer(self):
        """Pause the timer"""
        self.is_paused = True
        self.pause_btn.config(text="▶ Resume")
        self.status_label.config(text="Paused")
    
    def stop_timer(self):
        """Stop the timer"""
        result = messagebox.askyesno(
            "Stop Timer",
            "Are you sure you want to stop the current session?",
            icon='question'
        )
        if result:
            # Log the actual elapsed time from start to stop
            if self.start_time is not None:
                end_time = datetime.datetime.now()
                # Calculate total elapsed time (wall clock time)
                duration_minutes = (end_time - self.start_time).total_seconds() / 60
                
                # Only log if at least 1 second was used
                if duration_minutes > 0:
                    self.log_session(self.start_time, end_time, self.session_type, duration_minutes)
                    
                    # Show confirmation
                    messagebox.showinfo(
                        "Session Stopped",
                        f"Logged {duration_minutes:.2f} minutes of {self.session_type}."
                    )
            
            self.is_running = False
            self.is_paused = False
            self.start_btn.config(state=tk.NORMAL)
            self.pause_btn.config(state=tk.DISABLED, text="⏸ Pause")
            self.stop_btn.config(state=tk.DISABLED)
            self.work_btn.config(state=tk.NORMAL)
            self.break_btn.config(state=tk.NORMAL)
            self.status_label.config(text="Stopped")
            self.remaining_seconds = 0
            self.update_display()
    
    def run_timer(self):
        """Run the timer countdown"""
        if not self.is_running or self.is_paused:
            return
        
        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.update_display()
            self.root.after(1000, self.run_timer)
        else:
            self.timer_complete()
    
    def update_display(self):
        """Update the timer display"""
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        time_str = f"{minutes:02d}:{seconds:02d}"
        self.timer_label.config(text=time_str)
        
        # Update progress bar
        if self.total_seconds > 0:
            progress = ((self.total_seconds - self.remaining_seconds) / self.total_seconds) * 100
            self.progress_var.set(progress)
    
    def timer_complete(self):
        """Handle timer completion"""
        self.is_running = False
        self.is_paused = False
        
        # Log session
        end_time = datetime.datetime.now()
        duration_minutes = (end_time - self.start_time).total_seconds() / 60
        self.log_session(self.start_time, end_time, self.session_type, duration_minutes)
        
        # Send notification
        self.send_notification()
        
        # Reset UI
        self.start_btn.config(state=tk.NORMAL)
        self.pause_btn.config(state=tk.DISABLED, text="⏸ Pause")
        self.stop_btn.config(state=tk.DISABLED)
        self.work_btn.config(state=tk.NORMAL)
        self.break_btn.config(state=tk.NORMAL)
        self.status_label.config(text=f"{self.session_type.capitalize()} session complete!")
        
        # Show completion message
        messagebox.showinfo(
            "Session Complete! 🎉",
            f"Your {self.session_type} session is finished!\nGreat work!"
        )
    
    def send_notification(self):
        """Send desktop notification"""
        try:
            from plyer import notification
            notification.notify(
                title=f"{self.session_type.capitalize()} Complete!",
                message=f"Your {self.session_type} session is finished.",
                timeout=5
            )
        except ImportError:
            pass  # Notification library not available
    
    def log_session(self, start_time, end_time, session_type, duration_minutes):
        """Log session to CSV"""
        file_exists = os.path.exists(self.csv_file)
        
        with open(self.csv_file, 'a', newline='') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(['Start', 'End', 'Type', 'Duration (min)'])
            
            writer.writerow([
                start_time.strftime('%Y-%m-%d %H:%M:%S'),
                end_time.strftime('%Y-%m-%d %H:%M:%S'),
                session_type,
                round(duration_minutes, 2)
            ])
    
    def show_statistics(self):
        """Show statistics window"""
        stats_window = tk.Toplevel(self.root)
        stats_window.title("📊 Statistics")
        stats_window.geometry("600x500")
        stats_window.resizable(False, False)
        stats_window.configure(bg='#ECF0F1')
        
        # Center window
        stats_window.update_idletasks()
        width = stats_window.winfo_width()
        height = stats_window.winfo_height()
        x = (stats_window.winfo_screenwidth() // 2) - (width // 2)
        y = (stats_window.winfo_screenheight() // 2) - (height // 2)
        stats_window.geometry(f'{width}x{height}+{x}+{y}')
        
        # Title
        title = tk.Label(
            stats_window,
            text="📊 POMODORO STATISTICS",
            font=('Helvetica', 20, 'bold'),
            bg='#ECF0F1',
            fg='#2C3E50'
        )
        title.pack(pady=20)
        
        # Statistics content
        content_frame = tk.Frame(stats_window, bg='#ECF0F1', padx=20, pady=10)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        if not os.path.exists(self.csv_file):
            no_data = tk.Label(
                content_frame,
                text="No sessions logged yet.\nStart a timer to begin tracking!",
                font=('Helvetica', 14),
                bg='#ECF0F1',
                fg='#7F8C8D'
            )
            no_data.pack(expand=True)
            return
        
        with open(self.csv_file, 'r') as f:
            reader = csv.DictReader(f)
            sessions = list(reader)
        
        if not sessions:
            no_data = tk.Label(
                content_frame,
                text="No sessions logged yet.",
                font=('Helvetica', 14),
                bg='#ECF0F1',
                fg='#7F8C8D'
            )
            no_data.pack(expand=True)
            return
        
        # Calculate statistics
        work_total = sum(float(s['Duration (min)']) for s in sessions if s['Type'].lower() == 'work')
        break_total = sum(float(s['Duration (min)']) for s in sessions if s['Type'].lower() == 'break')
        work_count = sum(1 for s in sessions if s['Type'].lower() == 'work')
        break_count = sum(1 for s in sessions if s['Type'].lower() == 'break')
        
        # Stats display
        stats_text = f"""
Work Sessions: {work_count}
Work Time: {work_total:.2f} minutes ({work_total/60:.2f} hours)

Break Sessions: {break_count}
Break Time: {break_total:.2f} minutes ({break_total/60:.2f} hours)

Total Sessions: {len(sessions)}
Total Time: {work_total + break_total:.2f} minutes ({(work_total + break_total)/60:.2f} hours)
        """
        
        stats_display = tk.Label(
            content_frame,
            text=stats_text,
            font=('Helvetica', 12),
            bg='#ECF0F1',
            fg='#2C3E50',
            justify=tk.LEFT
        )
        stats_display.pack(pady=20)
        
        # Recent sessions
        recent_label = tk.Label(
            content_frame,
            text="Recent Sessions:",
            font=('Helvetica', 14, 'bold'),
            bg='#ECF0F1',
            fg='#2C3E50'
        )
        recent_label.pack(pady=(20, 10))
        
        # Create scrollable text area
        text_frame = tk.Frame(content_frame, bg='#ECF0F1')
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        text_area = tk.Text(
            text_frame,
            yscrollcommand=scrollbar.set,
            font=('Helvetica', 10),
            bg='white',
            fg='#2C3E50',
            padx=10,
            pady=10,
            wrap=tk.WORD
        )
        text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_area.yview)
        
        for session in sessions[-10:]:
            text_area.insert(tk.END, f"{session['Start']} - {session['Type']:5s} - {session['Duration (min)']:6s} min\n")
        
        text_area.config(state=tk.DISABLED)
        
        # Close button
        close_btn = tk.Button(
            stats_window,
            text="Close",
            font=('Helvetica', 12),
            bg='#3498DB',
            fg='white',
            activebackground='#2980B9',
            activeforeground='white',
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor='hand2',
            command=stats_window.destroy
        )
        close_btn.pack(pady=20)


def main():
    root = tk.Tk()
    app = PomodoroApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()

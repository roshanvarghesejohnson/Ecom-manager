# Pomodoro Timer

A beautiful desktop Pomodoro timer application for work sessions and breaks.

## Features

- **GUI Application**: Modern, user-friendly interface (Tkinter)
- **Command-line Version**: Terminal-based timer with progress bar
- **Work timer**: Default 25-minute sessions
- **Break timer**: Default 5-minute sessions
- **Pause/Resume**: Control your timer at any time
- **Session logging**: Automatically logs all sessions to `sessions.csv`
- **Desktop notifications**: Uses `plyer` if available
- **Statistics**: View your productivity stats
- **Visual progress bar**: See time remaining at a glance

## Installation

### Quick Setup

**First, install Tkinter (required for GUI):**
```bash
sudo apt-get update
sudo apt-get install -y python3-tk
```

**Then run the setup and launch:**
```bash
./setup.sh
./launch.sh
```

This will:
1. Create a virtual environment
2. Install all dependencies
3. Launch the GUI application

### Manual Installation

#### System Requirements

**Linux/Ubuntu:**
```bash
sudo apt-get install python3-tk python3-venv
```

**macOS:**
```bash
brew install python-tk
```

**Windows:** Tkinter comes pre-installed with Python

#### Step-by-step Setup

1. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python3 pomodoro_gui.py
```

### Python Dependencies

Installed via `pip install -r requirements.txt`:
- **plyer** - Desktop notifications

No other dependencies required - uses built-in Tkinter for GUI.

## Usage

### GUI Application (Recommended)
```bash
python pomodoro_gui.py
```

Features:
- Click buttons to start work/break timers
- Pause and resume your sessions
- View statistics window
- Modern, intuitive interface

### Command-line Version
```bash
# Start a work session (25 minutes)
python pomodoro_timer.py work

# Start a break (5 minutes)
python pomodoro_timer.py break

# Custom duration (useful for testing)
python pomodoro_timer.py work --minutes 1
python pomodoro_timer.py break --minutes 0.5

# View summary
python pomodoro_timer.py work --summary
```

## Session Logging

All sessions are automatically logged to `sessions.csv` with:
- Start time
- End time
- Session type (work/break)
- Duration

## Keyboard Interrupt

Press `Ctrl+C` to cancel a running timer at any time.

## Examples

```bash
# Standard 25-minute work session
python pomodoro_timer.py work

# Quick 1-minute test
python pomodoro_timer.py work --minutes 1

# View your productivity stats
python pomodoro_timer.py work --summary
```

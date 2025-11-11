# Pomodoro Timer - Project Summary

## Overview
A complete Pomodoro timer application with both GUI and command-line interfaces, designed for productivity and time management.

## Project Structure

```
├── pomodoro_gui.py      # GUI application (Tkinter)
├── pomodoro_timer.py    # CLI application
├── setup.sh             # Automated setup script
├── launch.sh            # Launcher script
├── requirements.txt     # Python dependencies
├── .gitignore          # Git ignore file
├── sessions.csv        # Session logs (auto-generated)
├── venv/               # Virtual environment
└── README.md           # Documentation
```

## Features

### Core Functionality
- ✅ 25-minute work sessions (default)
- ✅ 5-minute break sessions (default)
- ✅ Session logging to CSV
- ✅ Desktop notifications
- ✅ Statistics tracking

### GUI Features
- ✅ Modern, intuitive interface
- ✅ Pause/Resume functionality
- ✅ Progress bar with percentage
- ✅ Statistics window
- ✅ Color-coded buttons

### CLI Features
- ✅ Fixed-width progress bar (no text shifting)
- ✅ Percentage completion
- ✅ Custom duration override
- ✅ Summary statistics

## Installation

### Quick Start
```bash
./setup.sh    # Install dependencies
./launch.sh   # Run GUI
```

### Manual Installation
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 pomodoro_gui.py
```

## Usage

### GUI Application
```bash
./launch.sh
# or
python3 pomodoro_gui.py
```

### Command Line
```bash
# Work session (25 min)
python3 pomodoro_timer.py work

# Break (5 min)
python3 pomodoro_timer.py break

# Custom duration
python3 pomodoro_timer.py work --minutes 10

# View statistics
python3 pomodoro_timer.py work --summary
```

## Dependencies

- **python3** - Python 3.x
- **python3-tk** - Tkinter for GUI (system package)
- **plyer** - Desktop notifications (pip package)

## Technical Details

### Virtual Environment
All dependencies are installed in an isolated virtual environment to:
- Avoid polluting system Python
- Ensure version consistency
- Simplify deployment

### Session Logging
Sessions are automatically logged to `sessions.csv` with:
- Start time
- End time
- Session type (work/break)
- Duration in minutes

### Notifications
Uses `plyer` library for cross-platform desktop notifications with fallback to console output.

## Future Enhancements

Potential improvements:
- Sound alerts for session completion
- Custom duration presets
- Daily/weekly statistics
- Export data to other formats
- Multi-theme support
- System tray integration


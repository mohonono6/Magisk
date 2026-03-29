# Pomodoro Timer App

A beautiful and functional Pomodoro timer application built with Python and PyQt6.

## Features

- 🍅 **25-minute work sessions** - Classic Pomodoro technique
- ☕ **Short breaks (5 min)** - After each work session
- 🌴 **Long breaks (15 min)** - After every 4 work sessions
- ⏱ **Visual countdown timer** - Large, easy-to-read display
- 📊 **Progress bar** - Track your session progress
- 🔔 **System tray integration** - Minimize to tray, get notifications
- 🎨 **Modern UI** - Clean, colorful interface
- ▶️ **Start/Pause/Reset/Skip** - Full control over your sessions

## Installation

1. Make sure you have Python 3.8+ installed

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
python pomodoro.py
```

### How to Use

1. Click **Start** to begin a 25-minute focus session
2. Work until the timer ends
3. Take a break when notified
4. After 4 sessions, enjoy a longer break
5. Use **Pause** to temporarily stop the timer
6. Use **Reset** to restart the current session
7. Use **Skip** to move to the next session

### System Tray

- Close the window to minimize to system tray
- Double-click the tray icon to restore the window
- Right-click the tray icon for menu options

## Customization

You can modify the timer durations in `pomodoro.py`:

```python
WORK_TIME = 25 * 60      # 25 minutes
SHORT_BREAK = 5 * 60     # 5 minutes
LONG_BREAK = 15 * 60     # 15 minutes
```

## Requirements

- Python 3.8+
- PyQt6

## License

MIT License

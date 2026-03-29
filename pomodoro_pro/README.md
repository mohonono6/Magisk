# 🍅 Pomodoro Pro

An advanced, feature-rich Pomodoro timer application built with **PyQt6** and **Python**.

## ✨ New Advanced Features

### 🎯 Core Timer Enhancements
- **Customizable Intervals**: Set your own Work, Short Break, and Long Break durations
- **Smart Session Tracking**: Automatically schedules long breaks after X sessions
- **Auto-start Options**: Automatically begin breaks or work sessions
- **Skip Functionality**: Skip current session if needed
- **Visual Progress Bar**: Real-time visualization of session progress

### 📋 Task Management System
- **Add/Edit/Delete Tasks**: Full CRUD operations for your todo list
- **Task Completion Tracking**: Mark tasks as done with visual feedback
- **Persistent Storage**: Tasks are saved between sessions
- **Double-click to Edit**: Quick task modification

### 📊 Statistics & Analytics
- **Daily Sessions Counter**: Track today's productivity
- **Weekly Overview**: See your weekly performance
- **Total Focus Time**: Cumulative time spent in focus mode
- **Session History**: Complete log of all completed sessions with timestamps

### 🎨 User Interface
- **Dark/Light Theme Toggle**: Switch between modern themes
- **Tabbed Interface**: Organized sections (Timer, Tasks, Statistics)
- **Responsive Design**: Clean, professional layout
- **System Tray Integration**: Minimize to tray, double-click to restore
- **Customizable Font Size**: Adjust text size in settings

### 🔔 Notifications & Sounds
- **Sound Alerts**: Audio notifications for session changes
- **Thread-safe Sound Player**: No UI freezing during notifications
- **Configurable Sounds**: Enable/disable sound effects

### 💾 Data Persistence
- **JSON Configuration**: All settings saved automatically
- **History Logging**: Complete session history stored locally
- **Auto-save**: Data saved on close and after important actions

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- PyQt6

### Setup

1. **Navigate to the project directory:**
   ```bash
   cd /workspace/pomodoro_pro
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python pomodoro_pro.py
   ```

## 📖 Usage Guide

### Basic Timer Operations
1. **Start/Pause**: Click the Start button to begin a session
2. **Reset**: Reset the current timer to its initial value
3. **Skip**: Skip to the next session type
4. **Switch Mode**: Manually switch between Work, Short Break, and Long Break

### Managing Tasks
1. Go to the **Tasks** tab
2. Type a task name and press Enter or click "Add"
3. Double-click a task to edit it
4. Select a task and click "Complete" to mark it done
5. Select a task and click "Delete" to remove it

### Viewing Statistics
1. Go to the **Statistics** tab
2. View your daily, weekly, and total focus time
3. Stats update automatically after each completed work session

### Customizing Settings
1. Click the **⚙️ Settings** button
2. Adjust:
   - Work duration (1-120 minutes)
   - Short break duration (1-60 minutes)
   - Long break duration (1-60 minutes)
   - Sessions before long break (2-10)
   - Auto-start preferences
   - Sound enable/disable
   - Theme (Light/Dark)
3. Click **OK** to save changes

## 📁 Project Structure

```
pomodoro_pro/
├── pomodoro_pro.py      # Main application code
├── requirements.txt     # Python dependencies
├── README.md           # This file
├── assets/             # Future assets folder (icons, sounds)
├── pomodoro_pro_config.json    # Auto-generated settings file
└── pomodoro_pro_history.json   # Auto-generated session history
```

## 🛠️ Technical Details

### Classes
- **PomodoroPro**: Main window and timer logic
- **SettingsDialog**: Configuration interface
- **TaskManager**: Task management widget
- **StatsWidget**: Statistics display
- **SoundPlayer**: Thread-safe audio notification handler

### Technologies Used
- **PyQt6**: GUI framework
- **JSON**: Data persistence
- **QThread**: Non-blocking sound playback
- **datetime**: Time tracking and statistics

## 🎨 Themes

The app supports two beautiful themes:
- **Light Theme**: Clean white background with dark text
- **Dark Theme**: Modern dark gray background with light text (easy on the eyes!)

## 🔮 Future Enhancements (Ideas)
- [ ] Custom sound file support
- [ ] Export statistics to CSV/PDF
- [ ] Cloud sync for tasks and history
- [ ] Pomodoro streak tracking
- [ ] Custom color schemes
- [ ] Minimalist focus mode (hide all but timer)
- [ ] Keyboard shortcuts
- [ ] Notification system integration (desktop notifications)

## 📝 License

This project is open source and available for educational purposes.

## 🤝 Contributing

Feel free to fork this project and add your own features!

---

**Stay productive! 🍅**

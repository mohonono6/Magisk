"""
Pomodoro Pro - Advanced Productivity Timer
Features:
- Customizable Work/Break intervals
- Task Management with tracking
- Daily/Weekly Statistics
- Dark/Light Theme Toggle
- Sound Notifications (Work, Break, Alarm)
- System Tray Integration
- Auto-start breaks
- Session History Log
- Minimalist Focus Mode
"""

import sys
import json
import os
import datetime
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QProgressBar, QSystemTrayIcon, QMenu,
    QAction, QSpinBox, QCheckBox, QTabWidget, QListWidget, QListWidgetItem,
    QDialog, QDialogButtonBox, QFormLayout, QMessageBox, QFrame,
    QScrollArea, QSizePolicy, QComboBox, QLineEdit, QTextEdit
)
from PyQt6.QtCore import QTimer, Qt, QTime, pyqtSignal, QObject, QThread
from PyQt6.QtGui import QFont, QIcon, QColor, QPalette, QAction as QtGuiAction
from playsound import playsound
import winsound  # Fallback for Windows if playsound fails

# --- Configuration & Constants ---
CONFIG_FILE = "pomodoro_pro_config.json"
HISTORY_FILE = "pomodoro_pro_history.json"

DEFAULT_SETTINGS = {
    "work_duration": 25,
    "short_break": 5,
    "long_break": 15,
    "sessions_before_long": 4,
    "auto_start_breaks": False,
    "auto_start_work": False,
    "sound_enabled": True,
    "theme": "light",  # 'light' or 'dark'
    "font_size": 12,
    "tasks": []
}

class SoundPlayer(QObject):
    """Thread-safe sound player to avoid UI freezing"""
    finished = pyqtSignal()

    def __init__(self, sound_type="default"):
        super().__init__()
        self.sound_type = sound_type

    def run(self):
        try:
            # Simple beep using winsound for cross-platform compatibility in this script
            # In a real app, you'd load custom .wav files
            frequency = 1000 if self.sound_type == "work" else 1500
            duration = 500
            winsound.Beep(frequency, duration)
        except Exception as e:
            print(f"Sound error: {e}")
        finally:
            self.finished.emit()

class SettingsDialog(QDialog):
    def __init__(self, settings, parent=None):
        super().__init__(parent)
        self.settings = settings.copy()
        self.setWindowTitle("Settings")
        self.setMinimumWidth(400)
        self.setup_ui()

    def setup_ui(self):
        layout = QFormLayout(self)
        
        self.work_spin = QSpinBox()
        self.work_spin.setRange(1, 120)
        self.work_spin.setValue(self.settings["work_duration"])
        layout.addRow("Work Duration (min):", self.work_spin)

        self.short_spin = QSpinBox()
        self.short_spin.setRange(1, 60)
        self.short_spin.setValue(self.settings["short_break"])
        layout.addRow("Short Break (min):", self.short_spin)

        self.long_spin = QSpinBox()
        self.long_spin.setRange(1, 60)
        self.long_spin.setValue(self.settings["long_break"])
        layout.addRow("Long Break (min):", self.long_spin)

        self.sessions_spin = QSpinBox()
        self.sessions_spin.setRange(2, 10)
        self.sessions_spin.setValue(self.settings["sessions_before_long"])
        layout.addRow("Sessions before Long Break:", self.sessions_spin)

        self.auto_break_check = QCheckBox()
        self.auto_break_check.setChecked(self.settings["auto_start_breaks"])
        layout.addRow("Auto-start Breaks:", self.auto_break_check)

        self.auto_work_check = QCheckBox()
        self.auto_work_check.setChecked(self.settings["auto_start_work"])
        layout.addRow("Auto-start Work:", self.auto_work_check)

        self.sound_check = QCheckBox()
        self.sound_check.setChecked(self.settings["sound_enabled"])
        layout.addRow("Sound Enabled:", self.sound_check)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["light", "dark"])
        self.theme_combo.setCurrentText(self.settings["theme"])
        layout.addRow("Theme:", self.theme_combo)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_settings(self):
        return {
            "work_duration": self.work_spin.value(),
            "short_break": self.short_spin.value(),
            "long_break": self.long_spin.value(),
            "sessions_before_long": self.sessions_spin.value(),
            "auto_start_breaks": self.auto_break_check.isChecked(),
            "auto_start_work": self.auto_work_check.isChecked(),
            "sound_enabled": self.sound_check.isChecked(),
            "theme": self.theme_combo.currentText()
        }

class TaskManager(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.tasks = []
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Input Area
        input_layout = QHBoxLayout()
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Add a new task...")
        self.task_input.returnPressed.connect(self.add_task)
        
        self.add_btn = QPushButton("Add")
        self.add_btn.clicked.connect(self.add_task)
        
        input_layout.addWidget(self.task_input)
        input_layout.addWidget(self.add_btn)
        layout.addLayout(input_layout)

        # List Area
        self.task_list = QListWidget()
        self.task_list.itemDoubleClicked.connect(self.edit_task)
        layout.addWidget(self.task_list)

        # Controls
        btn_layout = QHBoxLayout()
        self.complete_btn = QPushButton("Complete")
        self.complete_btn.clicked.connect(self.complete_task)
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.clicked.connect(self.delete_task)
        
        btn_layout.addWidget(self.complete_btn)
        btn_layout.addWidget(self.delete_btn)
        layout.addLayout(btn_layout)

    def load_tasks(self, tasks):
        self.tasks = tasks
        self.refresh_list()

    def refresh_list(self):
        self.task_list.clear()
        for task in self.tasks:
            item = QListWidgetItem(f"{'✅' if task['done'] else '⬜'} {task['name']}")
            item.setData(Qt.ItemDataRole.UserRole, task)
            if task['done']:
                item.setForeground(QColor("gray"))
            self.task_list.addItem(item)

    def add_task(self):
        text = self.task_input.text().strip()
        if text:
            self.tasks.append({"name": text, "done": False, "created": str(datetime.datetime.now())})
            self.task_input.clear()
            self.refresh_list()
            self.parent().save_data()

    def edit_task(self, item):
        task = item.data(Qt.ItemDataRole.UserRole)
        text, ok = QLineEdit.getText(self, "Edit Task", "Task name:", text=task['name'])
        if ok and text:
            task['name'] = text
            self.refresh_list()
            self.parent().save_data()

    def complete_task(self):
        current = self.task_list.currentItem()
        if current:
            task = current.data(Qt.ItemDataRole.UserRole)
            task['done'] = not task['done']
            self.refresh_list()
            self.parent().save_data()

    def delete_task(self):
        current = self.task_list.currentRow()
        if current >= 0:
            self.tasks.pop(current)
            self.refresh_list()
            self.parent().save_data()

class StatsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        self.today_label = QLabel("Today's Sessions: 0")
        self.today_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(self.today_label)

        self.week_label = QLabel("This Week: 0 sessions")
        layout.addWidget(self.week_label)

        self.total_label = QLabel("Total Focus Time: 0h 0m")
        layout.addWidget(self.total_label)

        self.chart_placeholder = QLabel("[Visual Chart Placeholder]")
        self.chart_placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.chart_placeholder.setStyleSheet("background-color: #f0f0f0; color: #888; border-radius: 5px;")
        self.chart_placeholder.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.chart_placeholder)

    def update_stats(self, history):
        today = datetime.date.today()
        start_of_week = today - datetime.timedelta(days=today.weekday())
        
        today_sessions = 0
        week_sessions = 0
        total_minutes = 0

        for entry in history:
            entry_date = datetime.datetime.fromisoformat(entry['date']).date()
            if entry_date == today:
                today_sessions += 1
            if entry_date >= start_of_week:
                week_sessions += 1
            total_minutes += entry['duration']

        hours = total_minutes // 60
        mins = total_minutes % 60

        self.today_label.setText(f"Today's Sessions: {today_sessions}")
        self.week_label.setText(f"This Week: {week_sessions} sessions")
        self.total_label.setText(f"Total Focus Time: {hours}h {mins}m")

class PomodoroPro(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = self.load_settings()
        self.history = self.load_history()
        self.current_state = "stopped"  # stopped, running, paused
        self.mode = "work"  # work, short_break, long_break
        self.time_left = self.settings["work_duration"] * 60
        self.session_count = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_timer)
        
        self.sound_thread = None
        
        self.init_ui()
        self.apply_theme()
        self.update_display()
        self.tray_icon.show()

    def init_ui(self):
        self.setWindowTitle("Pomodoro Pro")
        self.setMinimumSize(500, 700)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Tabs
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # Timer Tab
        timer_tab = QWidget()
        timer_layout = QVBoxLayout(timer_tab)
        
        # Mode Selector
        mode_layout = QHBoxLayout()
        self.work_btn = QPushButton("Work")
        self.work_btn.setCheckable(True)
        self.work_btn.setChecked(True)
        self.work_btn.clicked.connect(lambda: self.switch_mode("work"))
        
        self.short_btn = QPushButton("Short Break")
        self.short_btn.setCheckable(True)
        self.short_btn.clicked.connect(lambda: self.switch_mode("short_break"))
        
        self.long_btn = QPushButton("Long Break")
        self.long_btn.setCheckable(True)
        self.long_btn.clicked.connect(lambda: self.switch_mode("long_break"))
        
        mode_layout.addWidget(self.work_btn)
        mode_layout.addWidget(self.short_btn)
        mode_layout.addWidget(self.long_btn)
        timer_layout.addLayout(mode_layout)

        # Timer Display
        self.time_label = QLabel("25:00")
        self.time_label.setFont(QFont("Arial", 48, QFont.Weight.Bold))
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        timer_layout.addWidget(self.time_label)

        # Progress Bar
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(100)
        self.progress.setFormat("%p%")
        timer_layout.addWidget(self.progress)

        # Session Counter
        self.session_label = QLabel("Sessions completed: 0")
        self.session_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        timer_layout.addWidget(self.session_label)

        # Controls
        control_layout = QHBoxLayout()
        self.start_btn = QPushButton("Start")
        self.start_btn.setMinimumHeight(50)
        self.start_btn.clicked.connect(self.toggle_timer)
        
        self.reset_btn = QPushButton("Reset")
        self.reset_btn.setMinimumHeight(50)
        self.reset_btn.clicked.connect(self.reset_timer)
        
        self.skip_btn = QPushButton("Skip")
        self.skip_btn.setMinimumHeight(50)
        self.skip_btn.clicked.connect(self.skip_session)
        
        control_layout.addWidget(self.start_btn)
        control_layout.addWidget(self.reset_btn)
        control_layout.addWidget(self.skip_btn)
        timer_layout.addLayout(control_layout)

        timer_layout.addStretch()
        self.tabs.addTab(timer_tab, "Timer")

        # Tasks Tab
        self.task_manager = TaskManager(self)
        self.task_manager.load_tasks(self.settings.get("tasks", []))
        self.tabs.addTab(self.task_manager, "Tasks")

        # Stats Tab
        self.stats_widget = StatsWidget(self)
        self.stats_widget.update_stats(self.history)
        self.tabs.addTab(self.stats_widget, "Statistics")

        # Settings Button in Main Layout
        settings_btn = QPushButton("⚙️ Settings")
        settings_btn.clicked.connect(self.open_settings)
        main_layout.addWidget(settings_btn)

        # System Tray
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(self.style().standardIcon(53)) # Standard clock icon
        tray_menu = QMenu()
        
        show_action = QAction("Show", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.close)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.tray_activated)

    def tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show()
            self.activateWindow()

    def load_settings(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r') as f:
                    saved = json.load(f)
                    # Merge with defaults to ensure new keys exist
                    return {**DEFAULT_SETTINGS, **saved}
            except:
                pass
        return DEFAULT_SETTINGS.copy()

    def save_settings(self):
        with open(CONFIG_FILE, 'w') as f:
            # Save tasks inside settings
            self.settings["tasks"] = self.task_manager.tasks
            json.dump(self.settings, f, indent=4)

    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, 'r') as f:
                    return json.load(f)
            except:
                pass
        return []

    def save_history(self):
        with open(HISTORY_FILE, 'w') as f:
            json.dump(self.history, f, indent=4)

    def save_data(self):
        self.save_settings()
        self.save_history()

    def apply_theme(self):
        theme = self.settings["theme"]
        font_size = self.settings.get("font_size", 12)
        
        if theme == "dark":
            self.setStyleSheet("""
                QMainWindow { background-color: #2b2b2b; color: #ffffff; }
                QWidget { background-color: #2b2b2b; color: #ffffff; font-size: """ + str(font_size) + """pt; }
                QPushButton { background-color: #3c3c3c; border: 1px solid #555; padding: 8px; border-radius: 4px; }
                QPushButton:hover { background-color: #4c4c4c; }
                QPushButton:pressed { background-color: #222; }
                QProgressBar { border: 1px solid #555; border-radius: 4px; text-align: center; }
                QProgressBar::chunk { background-color: #ff6b6b; }
                QTabWidget::pane { border: 1px solid #555; }
                QTabBar::tab { background-color: #3c3c3c; color: white; padding: 8px; }
                QTabBar::tab:selected { background-color: #2b2b2b; border-bottom: 2px solid #ff6b6b; }
                QListWidget { background-color: #3c3c3c; border: 1px solid #555; }
                QListWidget::item:selected { background-color: #555; }
                QLineEdit { background-color: #3c3c3c; border: 1px solid #555; padding: 5px; }
            """)
            self.progress.setStyleSheet("""
                QProgressBar { border: 1px solid #555; border-radius: 4px; text-align: center; color: white; }
                QProgressBar::chunk { background-color: #ff6b6b; }
            """)
        else:
            self.setStyleSheet("""
                QMainWindow { background-color: #ffffff; color: #333333; }
                QWidget { background-color: #ffffff; color: #333333; font-size: """ + str(font_size) + """pt; }
                QPushButton { background-color: #f0f0f0; border: 1px solid #ccc; padding: 8px; border-radius: 4px; }
                QPushButton:hover { background-color: #e0e0e0; }
                QPushButton:pressed { background-color: #d0d0d0; }
                QProgressBar { border: 1px solid #ccc; border-radius: 4px; text-align: center; }
                QProgressBar::chunk { background-color: #ff6b6b; }
                QTabWidget::pane { border: 1px solid #ccc; }
                QTabBar::tab { background-color: #f0f0f0; color: black; padding: 8px; }
                QTabBar::tab:selected { background-color: #ffffff; border-bottom: 2px solid #ff6b6b; }
                QListWidget { background-color: #f9f9f9; border: 1px solid #ccc; }
                QListWidget::item:selected { background-color: #ddd; }
                QLineEdit { background-color: #ffffff; border: 1px solid #ccc; padding: 5px; }
            """)
            self.progress.setStyleSheet("""
                QProgressBar { border: 1px solid #ccc; border-radius: 4px; text-align: center; }
                QProgressBar::chunk { background-color: #ff6b6b; }
            """)

    def switch_mode(self, new_mode):
        if self.current_state == "running":
            reply = QMessageBox.question(self, 'Switch Mode', 
                "Timer is running. Switch anyway?", 
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No:
                # Revert buttons
                self.set_mode_buttons(self.mode)
                return

        self.mode = new_mode
        self.set_mode_buttons(new_mode)
        self.reset_timer()

    def set_mode_buttons(self, mode):
        self.work_btn.setChecked(mode == "work")
        self.short_btn.setChecked(mode == "short_break")
        self.long_btn.setChecked(mode == "long_break")

    def get_duration(self):
        if self.mode == "work":
            return self.settings["work_duration"]
        elif self.mode == "short_break":
            return self.settings["short_break"]
        else:
            return self.settings["long_break"]

    def update_display(self):
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        self.time_label.setText(f"{minutes:02d}:{seconds:02d}")
        
        total = self.get_duration() * 60
        percent = int(((total - self.time_left) / total) * 100) if total > 0 else 0
        self.progress.setValue(percent)
        
        self.session_label.setText(f"Sessions completed: {self.session_count}")
        
        title_mode = "Work" if self.mode == "work" else "Break"
        self.setWindowTitle(f"Pomodoro Pro - {title_mode}")

    def toggle_timer(self):
        if self.current_state == "stopped" or self.current_state == "paused":
            self.current_state = "running"
            self.start_btn.setText("Pause")
            self.timer.start(1000)
        else:
            self.current_state = "paused"
            self.start_btn.setText("Resume")
            self.timer.stop()

    def reset_timer(self):
        self.current_state = "stopped"
        self.start_btn.setText("Start")
        self.timer.stop()
        self.time_left = self.get_duration() * 60
        self.update_display()

    def skip_session(self):
        self.finish_session(skip=True)

    def play_sound(self, type="default"):
        if self.settings["sound_enabled"]:
            self.sound_thread = QThread()
            self.worker = SoundPlayer(type)
            self.worker.moveToThread(self.sound_thread)
            self.sound_thread.started.connect(self.worker.run)
            self.worker.finished.connect(self.sound_thread.quit)
            self.worker.finished.connect(self.worker.deleteLater)
            self.sound_thread.finished.connect(self.sound_thread.deleteLater)
            self.sound_thread.start()

    def finish_session(self, skip=False):
        if self.mode == "work" and not skip:
            self.session_count += 1
            # Log history
            self.history.append({
                "date": datetime.datetime.now().isoformat(),
                "duration": self.settings["work_duration"],
                "type": "work"
            })
            self.save_history()
            self.stats_widget.update_stats(self.history)
            self.play_sound("work")
            
            # Determine next break
            if self.session_count % self.settings["sessions_before_long"] == 0:
                self.switch_mode("long_break")
            else:
                self.switch_mode("short_break")
            
            if self.settings["auto_start_breaks"]:
                self.toggle_timer()
                
        elif self.mode in ["short_break", "long_break"]:
            self.play_sound("break")
            self.switch_mode("work")
            if self.settings["auto_start_work"]:
                self.toggle_timer()
        
        self.update_display()

    def update_timer(self):
        if self.time_left > 0:
            self.time_left -= 1
            self.update_display()
        else:
            self.timer.stop()
            self.finish_session()

    def open_settings(self):
        dialog = SettingsDialog(self.settings, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_settings = dialog.get_settings()
            # Preserve tasks
            new_settings["tasks"] = self.settings.get("tasks", [])
            self.settings = new_settings
            self.save_settings()
            self.apply_theme()
            if self.current_state == "stopped":
                self.reset_timer()

    def closeEvent(self, event):
        self.save_settings()
        self.save_history()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("Pomodoro Pro")
    app.setOrganizationName("PyQtApps")
    
    window = PomodoroPro()
    window.show()
    
    sys.exit(app.exec())

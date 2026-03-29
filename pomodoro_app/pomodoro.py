#!/usr/bin/env python3
"""
Pomodoro Timer Application using PyQt6

A simple and elegant Pomodoro timer with work/break cycles.
"""

import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QProgressBar, QSystemTrayIcon, QMenu,
    QMessageBox, QStyle
)
from PyQt6.QtCore import QTimer, Qt, pyqtSignal
from PyQt6.QtGui import QFont, QIcon, QAction


class PomodoroTimer(QMainWindow):
    """Main Pomodoro Timer Window"""
    
    # Timer signals
    timer_finished = pyqtSignal()
    
    # Time constants (in seconds)
    WORK_TIME = 25 * 60  # 25 minutes
    SHORT_BREAK = 5 * 60  # 5 minutes
    LONG_BREAK = 15 * 60  # 15 minutes
    
    def __init__(self):
        super().__init__()
        
        self.current_time = self.WORK_TIME
        self.total_time = self.WORK_TIME
        self.is_running = False
        self.is_work_session = True
        self.sessions_completed = 0
        
        self.init_ui()
        self.init_timer()
        self.init_system_tray()
        
    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("Pomodoro Timer")
        self.setMinimumSize(400, 300)
        self.setMaximumSize(500, 400)
        
        # Central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Title label
        self.title_label = QLabel("🍅 Focus Time")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(self.title_label)
        
        # Timer display
        self.timer_label = QLabel("25:00")
        self.timer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.timer_label.setFont(QFont("Arial", 48, QFont.Weight.Bold))
        self.timer_label.setStyleSheet("color: #2c3e50;")
        layout.addWidget(self.timer_label)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(100)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(10)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background-color: #ecf0f1;
                border-radius: 5px;
            }
            QProgressBar::chunk {
                background-color: #e74c3c;
                border-radius: 5px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        # Session info label
        self.session_label = QLabel("Session 1 - Work")
        self.session_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.session_label.setFont(QFont("Arial", 12))
        self.session_label.setStyleSheet("color: #7f8c8d;")
        layout.addWidget(self.session_label)
        
        # Button layout
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        # Start/Pause button
        self.start_button = QPushButton("▶ Start")
        self.start_button.setFixedHeight(50)
        self.start_button.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
            QPushButton:pressed {
                background-color: #219a52;
            }
        """)
        self.start_button.clicked.connect(self.toggle_timer)
        button_layout.addWidget(self.start_button)
        
        # Reset button
        self.reset_button = QPushButton("↻ Reset")
        self.reset_button.setFixedHeight(50)
        self.reset_button.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        self.reset_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #5dade2;
            }
            QPushButton:pressed {
                background-color: #2980b9;
            }
        """)
        self.reset_button.clicked.connect(self.reset_timer)
        button_layout.addWidget(self.reset_button)
        
        layout.addLayout(button_layout)
        
        # Skip button
        self.skip_button = QPushButton("⏭ Skip")
        self.skip_button.setFixedHeight(40)
        self.skip_button.setFont(QFont("Arial", 12))
        self.skip_button.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #bdc3c7;
            }
        """)
        self.skip_button.clicked.connect(self.skip_session)
        layout.addWidget(self.skip_button)
        
        # Apply custom styling to window
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ffffff;
            }
        """)
    
    def init_timer(self):
        """Initialize the timer"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_timer)
        self.timer_finished.connect(self.on_timer_finished)
    
    def init_system_tray(self):
        """Initialize system tray icon"""
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
            
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_TitleBarMenuButton))
        
        tray_menu = QMenu()
        
        show_action = QAction("Show", self)
        show_action.triggered.connect(self.show_normal)
        tray_menu.addAction(show_action)
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.close_application)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.tray_icon_activated)
        self.tray_icon.show()
    
    def show_normal(self):
        """Show the window normally"""
        self.showNormal()
        self.activateWindow()
        self.raise_()
    
    def tray_icon_activated(self, reason):
        """Handle tray icon activation"""
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_normal()
    
    def close_application(self):
        """Close the application"""
        self.timer.stop()
        self.tray_icon.hide()
        self.close()
    
    def closeEvent(self, event):
        """Handle window close event"""
        event.ignore()
        self.hide()
        if hasattr(self, 'tray_icon'):
            self.tray_icon.showMessage(
                "Pomodoro Timer",
                "Application minimized to system tray",
                QSystemTrayIcon.MessageIcon.Information,
                2000
            )
    
    def toggle_timer(self):
        """Toggle timer between start and pause"""
        if self.is_running:
            self.pause_timer()
        else:
            self.start_timer()
    
    def start_timer(self):
        """Start the timer"""
        self.is_running = True
        self.timer.start(1000)  # 1 second interval
        self.start_button.setText("⏸ Pause")
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #f39c12;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #f1c40f;
            }
            QPushButton:pressed {
                background-color: #d68910;
            }
        """)
    
    def pause_timer(self):
        """Pause the timer"""
        self.is_running = False
        self.timer.stop()
        self.start_button.setText("▶ Resume")
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
            QPushButton:pressed {
                background-color: #219a52;
            }
        """)
    
    def reset_timer(self):
        """Reset the timer to current session type"""
        self.timer.stop()
        self.is_running = False
        
        if self.is_work_session:
            self.current_time = self.WORK_TIME
            self.total_time = self.WORK_TIME
        else:
            self.current_time = self.SHORT_BREAK if self.sessions_completed % 4 != 0 else self.LONG_BREAK
            self.total_time = self.current_time
        
        self.update_display()
        self.start_button.setText("▶ Start")
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
            QPushButton:pressed {
                background-color: #219a52;
            }
        """)
    
    def skip_session(self):
        """Skip to the next session"""
        self.timer.stop()
        self.is_running = False
        self.next_session()
        self.start_button.setText("▶ Start")
    
    def update_timer(self):
        """Update the timer every second"""
        if self.current_time > 0:
            self.current_time -= 1
            self.update_display()
        else:
            self.timer.stop()
            self.timer_finished.emit()
    
    def update_display(self):
        """Update the timer display"""
        minutes = self.current_time // 60
        seconds = self.current_time % 60
        time_str = f"{minutes:02d}:{seconds:02d}"
        self.timer_label.setText(time_str)
        
        # Update progress bar
        progress = (self.current_time / self.total_time) * 100
        self.progress_bar.setValue(int(progress))
        
        # Update window title
        self.setWindowTitle(f"Pomodoro Timer - {time_str}")
    
    def on_timer_finished(self):
        """Handle when timer finishes"""
        if hasattr(self, 'tray_icon'):
            self.tray_icon.showMessage(
                "Pomodoro Timer",
                "Time's up! Take a break." if self.is_work_session else "Break's over! Time to focus.",
                QSystemTrayIcon.MessageIcon.Information,
                3000
            )
        
        # Play notification sound (optional - requires additional setup)
        # QApplication.beep()
        
        QMessageBox.information(
            self,
            "Time's Up!",
            "Great job! " + ("Take a break now." if self.is_work_session else "Ready to focus again?")
        )
        
        if self.is_work_session:
            self.sessions_completed += 1
        
        self.next_session()
    
    def next_session(self):
        """Move to the next session (work or break)"""
        if self.is_work_session:
            # Just finished work, now take a break
            self.is_work_session = False
            if self.sessions_completed % 4 == 0:
                # Long break after 4 sessions
                self.current_time = self.LONG_BREAK
                self.total_time = self.LONG_BREAK
                self.session_label.setText(f"Session {self.sessions_completed} - Long Break")
                self.title_label.setText("☕ Long Break")
            else:
                # Short break
                self.current_time = self.SHORT_BREAK
                self.total_time = self.SHORT_BREAK
                self.session_label.setText(f"Session {self.sessions_completed} - Short Break")
                self.title_label.setText("☕ Short Break")
            
            self.progress_bar.setStyleSheet("""
                QProgressBar {
                    background-color: #ecf0f1;
                    border-radius: 5px;
                }
                QProgressBar::chunk {
                    background-color: #3498db;
                    border-radius: 5px;
                }
            """)
        else:
            # Just finished break, now work
            self.is_work_session = True
            self.current_time = self.WORK_TIME
            self.total_time = self.WORK_TIME
            self.session_label.setText(f"Session {self.sessions_completed + 1} - Work")
            self.title_label.setText("🍅 Focus Time")
            
            self.progress_bar.setStyleSheet("""
                QProgressBar {
                    background-color: #ecf0f1;
                    border-radius: 5px;
                }
                QProgressBar::chunk {
                    background-color: #e74c3c;
                    border-radius: 5px;
                }
            """)
        
        self.update_display()
        self.is_running = False
        self.start_button.setText("▶ Start")
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
            QPushButton:pressed {
                background-color: #219a52;
            }
        """)


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("Pomodoro Timer")
    app.setOrganizationName("PomodoroApp")
    
    window = PomodoroTimer()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

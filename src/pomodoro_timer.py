import sys
import json
import os
from datetime import datetime, timedelta
from enum import Enum, auto

from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QHBoxLayout, QVBoxLayout, QMenu,
    QDialog, QListWidget, QLineEdit, QPushButton, QDateTimeEdit, QMessageBox,
    QListWidgetItem, QTextEdit, QCheckBox, QStyleOption, QStyle, QSpinBox, QFormLayout
)
from PySide6.QtCore import Qt, QTimer, QPoint
from PySide6.QtGui import QAction, QPainter, QColor, QBrush, QFont, QPen, QLinearGradient

class TimerState(Enum):
    STOPPED = auto()
    WORKING = auto()
    RESTING = auto()
    COUNTDOWN = auto()

SETTINGS_FILE = "timer_settings.json"

def load_settings():
    defaults = {
        "pomodoro_work_minutes": 25,
        "pomodoro_rest_minutes": 5,
        "countdown_minutes": 10,
        "todo_list": [],
        "current_task_index": -1,
        "window_position": None
    }
    if not os.path.exists(SETTINGS_FILE):
        return defaults
    try:
        with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
            settings = json.load(f)
            defaults.update(settings)
            
            is_dirty = False
            if defaults["current_task_index"] < 0 and defaults["todo_list"]:
                defaults["current_task_index"] = 0
                is_dirty = True
            
            if defaults["todo_list"] and defaults["current_task_index"] >= len(defaults["todo_list"]):
                 defaults["current_task_index"] = 0
                 is_dirty = True

            if is_dirty:
                print("修正了当前任务索引，正在重新保存设置...")
                save_settings(defaults)

            return defaults
    except (IOError, json.JSONDecodeError) as e:
        print(f"错误: 无法读取或解析设置文件 {SETTINGS_FILE}. 使用默认值. {e}")
        return defaults

def save_settings(settings):
    try:
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=4)
    except IOError as e:
        print(f"错误: 无法写入设置文件 {SETTINGS_FILE}. {e}")

class FlipDigit(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(40, 60)
        self._text = "0"
        self.font = QFont("Arial", 28, QFont.Weight.Bold)

    def set_text(self, text: str):
        if self._text != text:
            self._text = text
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, QColor(50, 50, 50))
        gradient.setColorAt(1, QColor(30, 30, 30))
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(self.rect(), 5, 5)
        pen = QPen(QColor(10, 10, 10))
        pen.setWidth(2)
        painter.setPen(pen)
        center_y = self.height() // 2
        painter.drawLine(0, center_y, self.width(), center_y)
        painter.setPen(QColor(230, 230, 230))
        painter.setFont(self.font)
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self._text)

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("计时器设置")
        self.setMinimumSize(450, 400)
        self.settings = load_settings()

        self.initial_settings = self.settings.copy()
        self.initial_settings['todo_list'] = list(self.settings.get('todo_list', []))

        form_layout = QFormLayout()
        self.work_spinbox = QSpinBox()
        self.work_spinbox.setRange(1, 120); self.work_spinbox.setSuffix(" 分钟")
        self.work_spinbox.setValue(self.settings.get("pomodoro_work_minutes", 25))
        self.rest_spinbox = QSpinBox()
        self.rest_spinbox.setRange(1, 60); self.rest_spinbox.setSuffix(" 分钟")
        self.rest_spinbox.setValue(self.settings.get("pomodoro_rest_minutes", 5))
        self.countdown_spinbox = QSpinBox()
        self.countdown_spinbox.setRange(1, 180); self.countdown_spinbox.setSuffix(" 分钟")
        self.countdown_spinbox.setValue(self.settings.get("countdown_minutes", 10))
        form_layout.addRow("番茄钟工作时长:", self.work_spinbox)
        form_layout.addRow("番茄钟休息时长:", self.rest_spinbox)
        form_layout.addRow("默认倒计时长:", self.countdown_spinbox)
        
        todo_layout = QVBoxLayout()
        todo_layout.addWidget(QLabel("待办事项列表:"))
        self.todo_list_widget = QListWidget()
        for task in self.settings.get("todo_list", []):
            self.todo_list_widget.addItem(task)
        todo_layout.addWidget(self.todo_list_widget)

        add_task_layout = QHBoxLayout()
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("输入新待办...")
        self.add_task_button = QPushButton("添加")
        add_task_layout.addWidget(self.task_input)
        add_task_layout.addWidget(self.add_task_button)
        todo_layout.addLayout(add_task_layout)
        self.remove_task_button = QPushButton("删除选中项")
        todo_layout.addWidget(self.remove_task_button, 0, Qt.AlignmentFlag.AlignRight)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        self.cancel_button = QPushButton("取消")
        self.save_button = QPushButton("保存并关闭")
        button_layout.addWidget(self.cancel_button)
        button_layout.addWidget(self.save_button)

        main_layout = QVBoxLayout(self)
        main_layout.addLayout(form_layout)
        main_layout.addSpacing(15)
        main_layout.addLayout(todo_layout)
        main_layout.addLayout(button_layout)

        self.save_button.clicked.connect(self.save_and_accept)
        self.cancel_button.clicked.connect(self.reject)
        self.add_task_button.clicked.connect(self.add_task)
        self.task_input.returnPressed.connect(self.add_task)
        self.remove_task_button.clicked.connect(self.remove_task)

    def has_unsaved_changes(self):
        if self.work_spinbox.value() != self.initial_settings['pomodoro_work_minutes']: return True
        if self.rest_spinbox.value() != self.initial_settings['pomodoro_rest_minutes']: return True
        if self.countdown_spinbox.value() != self.initial_settings['countdown_minutes']: return True
        
        current_todo_list = [self.todo_list_widget.item(i).text() for i in range(self.todo_list_widget.count())]
        if current_todo_list != self.initial_settings['todo_list']: return True
        
        return False

    def closeEvent(self, event):
        if self.has_unsaved_changes():
            reply = QMessageBox.question(self, "未保存的更改",
                                         "您有未保存的更改。要保存吗？",
                                         QMessageBox.StandardButton.Save | 
                                         QMessageBox.StandardButton.Discard | 
                                         QMessageBox.StandardButton.Cancel)
            if reply == QMessageBox.StandardButton.Save:
                self.save_and_accept()
                event.accept()
            elif reply == QMessageBox.StandardButton.Discard:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

    def add_task(self):
        task_text = self.task_input.text().strip()
        if task_text:
            self.todo_list_widget.addItem(task_text)
            self.task_input.clear()

    def remove_task(self):
        selected_items = self.todo_list_widget.selectedItems()
        if not selected_items: return
        for item in selected_items:
            self.todo_list_widget.takeItem(self.todo_list_widget.row(item))

    def save_and_accept(self):
        self.settings["pomodoro_work_minutes"] = self.work_spinbox.value()
        self.settings["pomodoro_rest_minutes"] = self.rest_spinbox.value()
        self.settings["countdown_minutes"] = self.countdown_spinbox.value()
        
        todo_list = [self.todo_list_widget.item(i).text() for i in range(self.todo_list_widget.count())]
        self.settings["todo_list"] = todo_list
        
        if self.settings["current_task_index"] >= len(todo_list):
            self.settings["current_task_index"] = 0 if todo_list else -1

        save_settings(self.settings)
        self.accept()

class CountdownWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.drag_position = None
        self.settings = load_settings()
        self.state = TimerState.STOPPED
        self.remaining_seconds = 0
 
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle("番茄计时器")
 
        self.status_label = QLabel("番茄计时器")
        self.status_label.setStyleSheet("color: white; font-size: 16px; font-weight: bold; background: transparent;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.task_label = QLabel("当前无任务")
        self.task_label.setStyleSheet("color: #c0c0c0; font-size: 12px; background: transparent;")
        self.task_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
 
        self.hour_digits = [FlipDigit() for _ in range(2)]
        self.min_digits = [FlipDigit() for _ in range(2)]
        self.sec_digits = [FlipDigit() for _ in range(2)]
 
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 10, 15, 20)
        main_layout.addWidget(self.status_label)
        main_layout.addWidget(self.task_label)
        main_layout.addSpacing(5)
 
        time_layout = QHBoxLayout()
        time_layout.setSpacing(2)
        for digit in self.hour_digits: time_layout.addWidget(digit)
        time_layout.addWidget(self._create_separator(":"))
        for digit in self.min_digits: time_layout.addWidget(digit)
        time_layout.addWidget(self._create_separator(":"))
        for digit in self.sec_digits: time_layout.addWidget(digit)
        main_layout.addLayout(time_layout)
 
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_timer)
        self.timer.start(1000)
        self._update_display_time(0)
        self._update_task_display()
 
        pos_data = self.settings.get("window_position")
        if pos_data and 'x' in pos_data and 'y' in pos_data:
            self.move(pos_data['x'], pos_data['y'])

    def _create_separator(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet("color: #a0a0a0; font-size: 24px; font-weight: bold; background: transparent; padding-bottom: 5px;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return label

    def _update_task_display(self):
        tasks = self.settings.get("todo_list", [])
        index = self.settings.get("current_task_index", -1)
        if tasks and 0 <= index < len(tasks):
            self.task_label.setText(f"正在进行: {tasks[index]}")
        else:
            self.task_label.setText("当前无任务")

    def next_task(self):
        tasks = self.settings.get("todo_list", [])
        if not tasks: return
        index = self.settings.get("current_task_index", -1)
        index = (index + 1) % len(tasks)
        self.settings["current_task_index"] = index
        save_settings(self.settings)
        self._update_task_display()

    def previous_task(self):
        tasks = self.settings.get("todo_list", [])
        if not tasks: return
        index = self.settings.get("current_task_index", -1)
        if index <= 0:
            index = len(tasks) - 1
        else:
            index -= 1
        self.settings["current_task_index"] = index
        save_settings(self.settings)
        self._update_task_display()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        background_color = QColor(40, 42, 45, 220)
        painter.setBrush(background_color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(self.rect(), 12, 12)

    def update_timer(self):
        if self.state in [TimerState.WORKING, TimerState.RESTING, TimerState.COUNTDOWN]:
            if self.remaining_seconds > 0:
                self.remaining_seconds -= 1
                self._update_display_time(self.remaining_seconds)
            else:
                if self.state == TimerState.WORKING:
                    self.start_resting()
                elif self.state == TimerState.RESTING or self.state == TimerState.COUNTDOWN:
                    self.stop_timer()
                    QMessageBox.information(self, "时间到！", "计时已结束。")

    def _update_display_time(self, total_seconds):
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        
        hour_str = f"{hours:02d}"
        min_str = f"{minutes:02d}"
        sec_str = f"{seconds:02d}"

        for i, char in enumerate(hour_str): self.hour_digits[i].set_text(char)
        for i, char in enumerate(min_str): self.min_digits[i].set_text(char)
        for i, char in enumerate(sec_str): self.sec_digits[i].set_text(char)

    def start_pomodoro(self):
        self.state = TimerState.WORKING
        self.status_label.setText("工作中...")
        self.remaining_seconds = self.settings.get("pomodoro_work_minutes", 25) * 60
        self._update_display_time(self.remaining_seconds)

    def start_resting(self):
        self.state = TimerState.RESTING
        self.status_label.setText("休息中...")
        self.remaining_seconds = self.settings.get("pomodoro_rest_minutes", 5) * 60
        self._update_display_time(self.remaining_seconds)
        QMessageBox.information(self, "工作结束！", "现在开始休息吧！")

    def start_countdown(self):
        self.state = TimerState.COUNTDOWN
        self.status_label.setText("倒计时中...")
        self.remaining_seconds = self.settings.get("countdown_minutes", 10) * 60
        self._update_display_time(self.remaining_seconds)

    def stop_timer(self):
        self.state = TimerState.STOPPED
        self.status_label.setText("番茄计时器")
        self.remaining_seconds = 0
        self._update_display_time(0)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        
        menu.addAction("开始番茄钟 (工作)", self.start_pomodoro)
        menu.addAction("开始倒计时", self.start_countdown)
        menu.addAction("停止计时", self.stop_timer)
        menu.addSeparator()

        task_menu = menu.addMenu("选择当前任务")
        tasks = self.settings.get("todo_list", [])
        current_index = self.settings.get("current_task_index", -1)

        if not tasks:
            task_menu.addAction("无待办事项").setEnabled(False)
        else:
            for i, task_text in enumerate(tasks):
                action = QAction(task_text, self, checkable=True)
                action.setChecked(i == current_index)
                action.triggered.connect(lambda checked=False, index=i: self.set_current_task(index))
                task_menu.addAction(action)

        menu.addSeparator()

        settings_action = QAction("设置", self)
        settings_action.triggered.connect(self.open_settings)
        menu.addAction(settings_action)

        stay_on_top_action = QAction("置顶", self, checkable=True)
        is_on_top = bool(self.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)
        stay_on_top_action.setChecked(is_on_top)
        stay_on_top_action.triggered.connect(self.toggle_stay_on_top)
        menu.addAction(stay_on_top_action)
        
        menu.addSeparator()
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)

        menu.exec(self.mapToGlobal(event.pos()))

    def open_settings(self):
        dialog = SettingsDialog(self)
        if dialog.exec():
            self.settings = load_settings()
            self._update_task_display()
            if self.state == TimerState.STOPPED:
                self.status_label.setText("设置已更新")
            QMessageBox.information(self, "成功", "设置已保存！")

    def toggle_stay_on_top(self, checked):
        self.hide()
        if checked:
            self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
        else:
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowStaysOnTopHint)
        self.show()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self.drag_position:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        self.drag_position = None
        event.accept()

    def closeEvent(self, event):
        pos = self.pos()
        self.settings['window_position'] = {'x': pos.x(), 'y': pos.y()}
        save_settings(self.settings)
        super().closeEvent(event)

    def set_current_task(self, index):
        self.settings["current_task_index"] = index
        save_settings(self.settings)
        self._update_task_display()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    widget = CountdownWidget()
    widget.show()
    sys.exit(app.exec())

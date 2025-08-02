import sys
import json
import os
from datetime import datetime, timedelta
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QHBoxLayout, QVBoxLayout, QMenu,
    QDialog, QListWidget, QLineEdit, QPushButton, QDateTimeEdit, QMessageBox,
    QListWidgetItem, QTextEdit, QCheckBox, QStyleOption, QStyle, QFrame, QFormLayout
)
from PySide6.QtCore import Qt, QTimer, QDateTime, QPoint
from PySide6.QtGui import QAction, QPainter, QColor, QBrush, QFont, QPen, QLinearGradient

def get_script_path():
    if getattr(sys, 'frozen', False):
        return sys.executable
    else:
        return f'"{sys.executable}" "{os.path.abspath(__file__)}"'

def set_autostart(enable=True):
    app_name = "DesktopCountdown"
    app_path = get_script_path()
    if sys.platform == "win32":
        import winreg
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_WRITE) as key:
                if enable:
                    winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, app_path)
                else:
                    winreg.DeleteValue(key, app_name)
            return True
        except FileNotFoundError:
            if not enable:
                return True
            return False
        except Exception as e:
            return False
    return False

def is_autostart_enabled():
    app_name = "DesktopCountdown"
    if sys.platform == "win32":
        import winreg
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ) as key:
                winreg.QueryValueEx(key, app_name)
            return True
        except FileNotFoundError:
            return False
        except Exception as e:
            return False
    return False

class DetailsPopup(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setMinimumWidth(350)
        self.title_label = QLabel("任务标题")
        self.description_label = QLabel("任务简介内容...")
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(15, 15, 15, 15)
        self.layout.setSpacing(10)
        self.layout.addWidget(self.title_label)
        self.layout.addWidget(self.description_label)
        self.setStyleSheet("""
            QWidget {
                background-color: rgba(40, 42, 45, 0.95);
                border: 1px solid #555;
                border-radius: 8px;
            }
        """)
        self.title_label.setStyleSheet("""
            color: #FFFFFF;
            font-size: 16px;
            font-weight: bold;
            border-bottom: 1px solid #666;
            padding-bottom: 8px;
            background-color: transparent;
            border-radius: 0;
            border-top: 0;
            border-left: 0;
            border-right: 0;
        """)
        self.description_label.setStyleSheet("""
            color: #D0D0D0;
            font-size: 14px;
            background-color: transparent;
            border: none;
        """)
        self.description_label.setWordWrap(True)

    def set_details(self, title, description):
        self.title_label.setText(title)
        self.description_label.setText(description if description else "没有提供简介。")
        self.adjustSize()

    def paintEvent(self, event):
        opt = QStyleOption()
        opt.initFrom(self)
        painter = QPainter(self)
        self.style().drawPrimitive(QStyle.PrimitiveElement.PE_Widget, opt, painter, self)

def get_base_path():
    if hasattr(sys, '_MEIPASS'):
        return sys._MEIPASS
    return os.path.abspath(os.path.dirname(__file__))

BASE_PATH = get_base_path()
APP_DATA_DIR = os.path.join(os.path.expanduser('~'), '.DesktopCountdown')
if not os.path.exists(APP_DATA_DIR):
    os.makedirs(APP_DATA_DIR)

DATA_FILE = os.path.join(APP_DATA_DIR, "countdown_targets.json")
ICON_PATH = os.path.join(BASE_PATH, "assets", "icon.ico")

def save_data(data):
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except IOError as e:
        print(f"错误: 无法写入文件 {DATA_FILE}. {e}")
 
def load_data():
    defaults = {"targets": [], "window_position": None}
    if not os.path.exists(DATA_FILE):
        return defaults
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
            if not content:
                return defaults
            
            data = json.loads(content)
            
            if isinstance(data, list):
                print("检测到旧版数据格式，正在迁移...")
                new_data = {"targets": data, "window_position": None}
                save_data(new_data)
                return new_data
            
            defaults.update(data)
            return defaults
        
    except (IOError, json.JSONDecodeError) as e:
        print(f"错误: 无法读取或解析文件 {DATA_FILE}. {e}")
        return defaults

def find_closest_future_target():
    data = load_data()
    targets = data.get('targets', [])
    
    now = datetime.now()
    future_targets = []

    for target in targets:
        try:
            target_time = datetime.fromisoformat(target['datetime_iso'])
            if target_time > now:
                future_targets.append(target)
        except (ValueError, KeyError, TypeError) as e:
            print(f"警告: 目标 '{target}' 的格式无效或缺少键，已跳过. {e}")
            continue

    if not future_targets:
        return None

    closest_target = min(future_targets, key=lambda t: datetime.fromisoformat(t['datetime_iso']))
    return closest_target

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
        self.setWindowTitle("设置")
        self.setMinimumSize(700, 450)
        self.data = load_data()
        self.targets = self.data['targets']

        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(15)

        left_panel = QVBoxLayout()
        left_panel.addWidget(QLabel("目标列表"))
        self.list_widget = QListWidget()
        self.list_widget.setFixedWidth(220)
        left_panel.addWidget(self.list_widget)

        right_panel = QVBoxLayout()
        
        form_frame = QFrame()
        form_layout = QFormLayout(form_frame)
        form_layout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
        self.name_input = QLineEdit()
        self.description_input = QTextEdit()
        self.description_input.setFixedHeight(100)
        self.datetime_edit = QDateTimeEdit(QDateTime.currentDateTime())
        self.datetime_edit.setCalendarPopup(True)
        self.datetime_edit.setDisplayFormat("yyyy-MM-dd HH:mm:ss")
        form_layout.addRow("名称:", self.name_input)
        form_layout.addRow("简介:", self.description_input)
        form_layout.addRow("目标时间:", self.datetime_edit)
        
        quick_date_layout = QHBoxLayout()
        quick_date_layout.addWidget(QLabel("快速设置:"))
        for days, text in [(1, "+1天"), (3, "+3天"), (7, "+1周"), (30, "+30天")]:
            btn = QPushButton(text)
            btn.clicked.connect(lambda d=days: self.add_days(d))
            quick_date_layout.addWidget(btn)
        quick_date_layout.addStretch()

        action_buttons_layout = QHBoxLayout()
        self.new_button = QPushButton("清空/新建")
        self.add_update_button = QPushButton("添加/更新目标")
        self.delete_button = QPushButton("删除选中")
        action_buttons_layout.addWidget(self.new_button)
        action_buttons_layout.addStretch()
        action_buttons_layout.addWidget(self.delete_button)
        action_buttons_layout.addWidget(self.add_update_button)

        bottom_layout = QHBoxLayout()
        self.autostart_checkbox = QCheckBox("开机自启动")
        self.autostart_checkbox.setChecked(is_autostart_enabled())
        self.close_button = QPushButton("关闭")
        bottom_layout.addWidget(self.autostart_checkbox)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.close_button)

        right_panel.addWidget(QLabel("目标详情"))
        right_panel.addWidget(form_frame)
        right_panel.addLayout(quick_date_layout)
        right_panel.addStretch()
        right_panel.addLayout(action_buttons_layout)
        right_panel.addSpacing(20)
        right_panel.addLayout(bottom_layout)

        main_layout.addLayout(left_panel)
        main_layout.addLayout(right_panel)

        self.list_widget.itemSelectionChanged.connect(self.on_item_selection_changed)
        self.new_button.clicked.connect(self.clear_inputs)
        self.add_update_button.clicked.connect(self.add_or_update_target)
        self.delete_button.clicked.connect(self.delete_target)
        self.autostart_checkbox.toggled.connect(self.on_autostart_toggled)
        self.close_button.clicked.connect(self.accept)

        self.populate_list()
        self.clear_inputs()


    def populate_list(self):
        self.list_widget.blockSignals(True)
        self.list_widget.clear()
        if not self.targets:
            item = QListWidgetItem("暂无目标")
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsSelectable)
            self.list_widget.addItem(item)
        else:
            sorted_targets = sorted(self.targets, key=lambda t: t['datetime_iso'])
            for target in sorted_targets:
                original_index = self.targets.index(target)
                dt_obj = datetime.fromisoformat(target['datetime_iso'])
                display_text = f"{target['name']}\n{dt_obj.strftime('%Y-%m-%d %H:%M')}"
                item = QListWidgetItem(display_text)
                item.setData(Qt.ItemDataRole.UserRole, original_index)
                self.list_widget.addItem(item)
        self.list_widget.blockSignals(False)

    def on_item_selection_changed(self):
        selected_items = self.list_widget.selectedItems()
        if not selected_items:
            self.add_update_button.setText("添加新目标")
            return

        item = selected_items[0]
        original_index = item.data(Qt.ItemDataRole.UserRole)
        if original_index is None:
            self.clear_inputs()
            return

        target = self.targets[original_index]
        self.name_input.setText(target.get('name', ''))
        self.description_input.setText(target.get('description', ''))
        qdt = QDateTime.fromString(target['datetime_iso'], Qt.DateFormat.ISODate)
        self.datetime_edit.setDateTime(qdt)
        self.add_update_button.setText("更新此目标")

    def add_or_update_target(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "输入错误", "目标名称不能为空！")
            return

        description = self.description_input.toPlainText().strip()
        dt = self.datetime_edit.dateTime()
        if dt.toPython() <= datetime.now():
            QMessageBox.warning(self, "输入错误", "目标时间必须在未来！")
            return

        datetime_iso = dt.toPython().isoformat()
        new_target_data = {'name': name, 'description': description, 'datetime_iso': datetime_iso}

        selected_items = self.list_widget.selectedItems()
        if selected_items and selected_items[0].data(Qt.ItemDataRole.UserRole) is not None:
            original_index = selected_items[0].data(Qt.ItemDataRole.UserRole)
            self.targets[original_index] = new_target_data
        else:
            self.targets.append(new_target_data)

        save_data(self.data)
        self.populate_list()
        self.clear_inputs()
        QMessageBox.information(self, "成功", "目标已保存！")

    def delete_target(self):
        selected_items = self.list_widget.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "操作无效", "请先从列表中选择一个要删除的目标。")
            return

        item = selected_items[0]
        original_index = item.data(Qt.ItemDataRole.UserRole)
        if original_index is None: return

        reply = QMessageBox.question(self, "确认删除", f"确定要删除目标 '{self.targets[original_index]['name']}' 吗？",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            del self.targets[original_index]
            save_data(self.data)
            self.populate_list()
            self.clear_inputs()


    def clear_inputs(self):
        self.list_widget.clearSelection()
        self.name_input.clear()
        self.description_input.clear()
        self.datetime_edit.setDateTime(QDateTime.currentDateTime().addSecs(3600))
        self.add_update_button.setText("添加新目标")

    def add_days(self, days_to_add):
        current_dt = self.datetime_edit.dateTime()
        self.datetime_edit.setDateTime(current_dt.addDays(days_to_add))

    def on_autostart_toggled(self, checked):
        if not set_autostart(checked):
            QMessageBox.critical(self, "操作失败", "设置开机自启动失败！\n请检查程序权限或手动设置。")
            self.autostart_checkbox.setChecked(not checked)

class CountdownWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.drag_position = None
        self.details_popup = None
        
        self.data = load_data()
        self.current_target_name = ""
        self.current_target_description = ""

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle("桌面倒计时")
        self.setMouseTracking(True)

        self.goal_label = QLabel("正在加载目标...")
        self.goal_label.setStyleSheet("color: white; font-size: 16px; font-weight: bold; background: transparent;")
        self.goal_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.day_digits = [FlipDigit() for _ in range(3)]
        self.hour_digits = [FlipDigit() for _ in range(2)]
        self.min_digits = [FlipDigit() for _ in range(2)]
        self.sec_digits = [FlipDigit() for _ in range(2)]

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 10, 15, 20)
        main_layout.addWidget(self.goal_label)
        main_layout.addSpacing(10)

        time_layout = QHBoxLayout()
        time_layout.setSpacing(2)
        for digit in self.day_digits: time_layout.addWidget(digit)
        time_layout.addWidget(self._create_separator("天"))
        for digit in self.hour_digits: time_layout.addWidget(digit)
        time_layout.addWidget(self._create_separator("时"))
        for digit in self.min_digits: time_layout.addWidget(digit)
        time_layout.addWidget(self._create_separator("分"))
        for digit in self.sec_digits: time_layout.addWidget(digit)
        time_layout.addWidget(self._create_separator("秒"))
        main_layout.addLayout(time_layout)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_countdown)
        self.timer.start(1000)
        self.update_countdown()

        pos_data = self.data.get("window_position")
        if pos_data and 'x' in pos_data and 'y' in pos_data:
            self.move(pos_data['x'], pos_data['y'])


    def _create_separator(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet("color: #a0a0a0; font-size: 20px; font-weight: normal; background: transparent; padding-bottom: 5px;")
        label.setAlignment(Qt.AlignmentFlag.AlignBottom)
        return label

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        background_color = QColor(40, 42, 45, 220)
        painter.setBrush(background_color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(self.rect(), 12, 12)

    def update_countdown(self):
        target = find_closest_future_target()
        if target is None:
            self.goal_label.setText("没有未来的目标")
            self.current_target_name = ""
            self.current_target_description = ""
            self._update_display_time(days=0, hours=0, mins=0, secs=0)
            if self.details_popup and self.details_popup.isVisible():
                self.details_popup.hide()
            return

        if self.current_target_name != target['name']:
            self.current_target_name = target.get('name', '')
            self.current_target_description = target.get('description', '')
            self.goal_label.setText(f"目标: {self.current_target_name}")

        target_time = datetime.fromisoformat(target['datetime_iso'])
        delta = target_time - datetime.now()
        if delta.total_seconds() <= 0:
            self.update_countdown()
            return

        days, hours, minutes, seconds = delta.days, delta.seconds // 3600, (delta.seconds % 3600) // 60, delta.seconds % 60
        self._update_display_time(days, hours, minutes, seconds)

    def _update_display_time(self, days, hours, mins, secs):
        day_str, hour_str, min_str, sec_str = f"{days:03d}", f"{hours:02d}", f"{mins:02d}", f"{secs:02d}"
        for i, char in enumerate(day_str): self.day_digits[i].set_text(char)
        for i, char in enumerate(hour_str): self.hour_digits[i].set_text(char)
        for i, char in enumerate(min_str): self.min_digits[i].set_text(char)
        for i, char in enumerate(sec_str): self.sec_digits[i].set_text(char)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        stay_on_top_action = QAction("置顶", self, checkable=True)
        is_on_top = bool(self.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)
        stay_on_top_action.setChecked(is_on_top)
        stay_on_top_action.triggered.connect(self.toggle_stay_on_top)
        menu.addAction(stay_on_top_action)
        settings_action = QAction("设置", self)
        settings_action.triggered.connect(self.open_settings)
        menu.addAction(settings_action)
        menu.addSeparator()
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)
        menu.exec(self.mapToGlobal(event.pos()))

    def open_settings(self):
        dialog = SettingsDialog(self)
        dialog.exec()
        self.update_countdown()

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
            
            if self.details_popup and self.details_popup.isVisible():
                popup_pos = self.mapToGlobal(QPoint(0, self.height() + 5))
                self.details_popup.move(popup_pos)
                
            event.accept()


    def mouseReleaseEvent(self, event):
        self.drag_position = None
        event.accept()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.current_target_name:
                if not self.details_popup or not self.details_popup.isVisible():
                    self.details_popup = DetailsPopup()
                    self.details_popup.setMouseTracking(True)
                    self.details_popup.installEventFilter(self)
                self.details_popup.set_details(self.current_target_name, self.current_target_description)
                popup_pos = self.mapToGlobal(QPoint(0, self.height() + 5))
                self.details_popup.move(popup_pos)
                self.details_popup.show()
            event.accept()

    def leaveEvent(self, event):
        QTimer.singleShot(100, self.check_and_hide_popup)
        super().leaveEvent(event)

    def eventFilter(self, watched, event):
        if watched == self.details_popup and event.type() == event.Type.Leave:
            QTimer.singleShot(100, self.check_and_hide_popup)
        return super().eventFilter(watched, event)

    def check_and_hide_popup(self):
        if not self.details_popup or not self.details_popup.isVisible():
            return
        mouse_pos = self.cursor().pos()
        on_main = self.geometry().contains(mouse_pos)
        on_popup = self.details_popup.geometry().contains(mouse_pos)
        if not on_main and not on_popup:
            self.details_popup.hide()
    def closeEvent(self, event):
        pos = self.pos()
        self.data['window_position'] = {'x': pos.x(), 'y': pos.y()}
        save_data(self.data)
        
        if self.details_popup:
            self.details_popup.close()
            
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    window = CountdownWidget()
    window.show()
    sys.exit(app.exec())


import sys
import json
import os
from datetime import datetime
from PySide6.QtWidgets import (
    QApplication, QWidget, QLabel, QHBoxLayout, QVBoxLayout, QMenu,
    QDialog, QListWidget, QLineEdit, QPushButton, QDateTimeEdit, QMessageBox,
    QListWidgetItem, QTextEdit, QCheckBox, QStyleOption, QStyle
)

from PySide6.QtCore import Qt, QTimer, QDateTime, QPoint
from PySide6.QtGui import QAction, QPainter, QColor, QBrush, QFont, QPen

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
                    print(f"'{app_name}' 已设置为开机自启动。")
                else:
                    winreg.DeleteValue(key, app_name)
                    print(f"'{app_name}' 已取消开机自启动。")
            return True
        except FileNotFoundError:
            if not enable:
                return True
            print(f"警告: 无法找到注册表项来删除 '{app_name}'。")
            return False
        except Exception as e:
            print(f"错误: 操作注册表失败。{e}")
            return False
    elif sys.platform == "darwin":
        print("macOS 的自启动设置需要手动创建 plist 文件，暂未自动实现。")
        return False
    elif sys.platform.startswith('linux'):
        print("Linux 的自启动设置需要创建 .desktop 文件，暂未自动实现。")
        return False
    else:
        print(f"不支持在 {sys.platform} 平台上自动设置开机启动。")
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
            print(f"错误: 检查自启动状态失败。{e}")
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

def save_targets(targets):
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(targets, f, ensure_ascii=False, indent=4)
    except IOError as e:
        print(f"错误: 无法写入文件 {DATA_FILE}. {e}")

def load_targets():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
            if not content:
                return []
            targets = json.loads(content)

        migrated = False
        for target in targets:
            if 'goal' in target and 'name' not in target:
                print(f"正在迁移旧格式目标: {target['goal']}")
                target['name'] = target['goal']
                target['description'] = ''
                del target['goal']
                migrated = True
        
        if migrated:
            print("数据格式已更新，正在保存...")
            save_targets(targets)

        return targets

    except (IOError, json.JSONDecodeError) as e:
        print(f"错误: 无法读取或解析文件 {DATA_FILE}. {e}")
        return []

def find_closest_future_target():
    targets = load_targets()
    now = datetime.now()
    future_targets = []

    for target in targets:
        try:
            target_time = datetime.fromisoformat(target['datetime_iso'])
            if target_time > now:
                future_targets.append(target)
        except (ValueError, KeyError) as e:
            print(f"警告: 目标 '{target.get('goal')}' 的日期格式无效或缺少键，已跳过. {e}")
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
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(30, 30, 30)))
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
        self.setWindowTitle("设置倒计时目标")
        self.setMinimumWidth(500)
        self.targets = load_targets()
        self.list_widget = QListWidget()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("输入目标名称 (必填)...")
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("输入目标简介 (可选)...")
        self.description_input.setFixedHeight(80)
        self.datetime_edit = QDateTimeEdit(QDateTime.currentDateTime())
        self.datetime_edit.setDisplayFormat("yyyy-MM-dd HH:mm:ss")
        self.datetime_edit.setCalendarPopup(True)
        self.add_update_button = QPushButton("添加/更新目标")
        self.delete_button = QPushButton("删除选中目标")
        self.close_button = QPushButton("关闭")
        self.autostart_checkbox = QCheckBox("开机自启动")
        self.autostart_checkbox.setChecked(is_autostart_enabled())
        main_layout = QVBoxLayout(self)
        list_layout = QVBoxLayout()
        list_layout.addWidget(QLabel("当前目标列表:"))
        list_layout.addWidget(self.list_widget)
        form_layout = QVBoxLayout()
        form_layout.addWidget(QLabel("目标详情:"))
        form_layout.addWidget(QLabel("名称:"))
        form_layout.addWidget(self.name_input)
        form_layout.addWidget(QLabel("简介:"))
        form_layout.addWidget(self.description_input)
        form_layout.addWidget(self.datetime_edit)
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.add_update_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addStretch()
        button_layout.addWidget(self.close_button)
        options_layout = QHBoxLayout()
        options_layout.addWidget(self.autostart_checkbox)
        options_layout.addStretch()
        main_layout.addLayout(list_layout)
        main_layout.addSpacing(15)
        main_layout.addLayout(form_layout)
        main_layout.addLayout(button_layout)
        main_layout.addSpacing(10)
        main_layout.addLayout(options_layout)
        self.list_widget.itemClicked.connect(self.on_item_clicked)
        self.add_update_button.clicked.connect(self.add_or_update_target)
        self.delete_button.clicked.connect(self.delete_target)
        self.close_button.clicked.connect(self.accept)
        self.autostart_checkbox.toggled.connect(self.on_autostart_toggled)
        self.populate_list()

    def populate_list(self):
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
                display_text = f"{target['name']} ({dt_obj.strftime('%Y-%m-%d %H:%M')})"
                item = QListWidgetItem(display_text)
                item.setData(Qt.ItemDataRole.UserRole, original_index)
                self.list_widget.addItem(item)

    def on_item_clicked(self, item):
        original_index = item.data(Qt.ItemDataRole.UserRole)
        if original_index is None:
            return

        target = self.targets[original_index]
        self.name_input.setText(target.get('name', ''))
        self.description_input.setText(target.get('description', ''))
        qdt = QDateTime.fromString(target['datetime_iso'], Qt.DateFormat.ISODate)
        self.datetime_edit.setDateTime(qdt)

    def add_or_update_target(self):
        name = self.name_input.text().strip()
        description = self.description_input.toPlainText().strip()
        if not name:
            QMessageBox.warning(self, "输入错误", "目标名称不能为空！")
            return

        dt = self.datetime_edit.dateTime()
        py_dt = dt.toPython()
        if py_dt <= datetime.now():
            QMessageBox.warning(self, "输入错误", "目标时间必须在未来！")
            return

        datetime_iso = py_dt.isoformat()
        new_target_data = {'name': name, 'description': description, 'datetime_iso': datetime_iso}

        selected_item = self.list_widget.currentItem()
        if selected_item and selected_item.data(Qt.ItemDataRole.UserRole) is not None:
            original_index = selected_item.data(Qt.ItemDataRole.UserRole)
            self.targets[original_index] = new_target_data
        else:
            self.targets.append(new_target_data)

        save_targets(self.targets)
        self.populate_list()
        self.clear_inputs()
        QMessageBox.information(self, "成功", "目标已保存！")

    def delete_target(self):
        selected_item = self.list_widget.currentItem()
        if not selected_item or selected_item.data(Qt.ItemDataRole.UserRole) is None:
            QMessageBox.warning(self, "操作无效", "请先从列表中选择一个要删除的目标。")
            return

        reply = QMessageBox.question(self, "确认删除",
                                     f"确定要删除目标 '{self.name_input.text()}' 吗？",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                     QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            original_index = selected_item.data(Qt.ItemDataRole.UserRole)
            del self.targets[original_index]
            save_targets(self.targets)
            self.populate_list()
            self.clear_inputs()

    def clear_inputs(self):
        self.name_input.clear()
        self.description_input.clear()
        self.datetime_edit.setDateTime(QDateTime.currentDateTime())
        self.list_widget.clearSelection()

    def on_autostart_toggled(self, checked):
        if not set_autostart(checked):
            QMessageBox.critical(self, "操作失败", "设置开机自启动失败！\n请检查程序权限或手动设置。")
            self.autostart_checkbox.setChecked(not checked)

class CountdownWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.drag_position = None
        self.current_target_name = ""
        self.current_target_description = ""
        self.details_popup = None
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle("桌面倒计时")
        self.setMouseTracking(True)
        self.goal_label = QLabel("正在加载目标...")
        self.goal_label.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        self.goal_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.day_digits = [FlipDigit() for _ in range(3)]
        self.hour_digits = [FlipDigit() for _ in range(2)]
        self.min_digits = [FlipDigit() for _ in range(2)]
        self.sec_digits = [FlipDigit() for _ in range(2)]
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(self.goal_label)
        time_layout = QHBoxLayout()
        time_layout.setSpacing(2)
        for digit in self.day_digits: time_layout.addWidget(digit)
        time_layout.addWidget(self._create_separator("天:"))
        for digit in self.hour_digits: time_layout.addWidget(digit)
        time_layout.addWidget(self._create_separator("时:"))
        for digit in self.min_digits: time_layout.addWidget(digit)
        time_layout.addWidget(self._create_separator("分:"))
        for digit in self.sec_digits: time_layout.addWidget(digit)
        time_layout.addWidget(self._create_separator("秒"))
        main_layout.addLayout(time_layout)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_countdown)
        self.timer.start(1000)
        self.update_countdown()

    def _create_separator(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet("color: white; font-size: 24px; font-weight: bold; padding-bottom: 5px;")
        label.setAlignment(Qt.AlignmentFlag.AlignBottom)
        return label

    def update_countdown(self):
        target = find_closest_future_target()

        if target is None:
            self.goal_label.setText("没有未来的目标")
            self.current_target_name = ""
            self.current_target_description = ""
            self._update_display_time(days=0, hours=0, mins=0, secs=0)


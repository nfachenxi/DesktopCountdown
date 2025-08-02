# 桌面计时器小组件 (Desktop Timer Widgets)

一个包含两款简洁、美观、可常驻桌面的计时器小工具的集合：一款用于长期目标的**倒计时器**，以及一款用于短期专注的**番茄钟**。

### 倒计时器 (Countdown Widget)

![Countdown Widget Screenshot](https://image.nfasystem.top/img-nfa/2025%2F08%2F7b7cee12e8586eb9556352915fe7cc1d.ext.png)

### 番茄钟 (Pomodoro Timer)

![Pomodoro Timer Screenshot](https://image.nfasystem.top/img-nfa/2025%2F08%2Fd2d87ab03e3acc1897b83581c81c0c87.ext.png)

---

## ✨ 功能特性

### 倒计时器 (`countdown_app.py`)

- **翻牌式倒计时**：以 `xxx天:xx时:xx分:xx秒` 的经典翻牌动画形式展示时间流逝。
- **多目标管理**：通过设置界面可以添加、修改、删除多个倒计时目标。
- **智能目标切换**：自动将时间上最接近的未到期目标作为当前倒计时。
- **任务详情速览**：双击主界面可弹出悬浮窗，查看当前目标的详细描述。
- **窗口位置记忆**：自动保存并恢复窗口在桌面的最后位置。
- **高度可定制**：支持窗口置顶、开机自启动，并可通过鼠标左键拖动。

### 番茄钟 (`pomodoro_timer.py`)

- **番茄工作法支持**：内置工作/休息循环，帮助你保持专注和高效。
- **灵活的倒计时**：除了番茄钟，还提供一个可自定义时长的通用倒计时功能。
- **集成待办列表**：在设置中管理你的待办事项，并在主界面显示当前任务。
- **快速任务切换**：通过右键菜单直接选择并切换到任何一个待办事项。
- **窗口位置记忆**：自动保存并恢复窗口在桌面的最后位置。
- **可配置时长**：工作、休息和倒计时的时长均可在设置中轻松调整。

---

## 🚀 如何使用

### 对于普通用户

1.  前往 [Releases](https://github.com/nfachenxi/DesktopCountdown/releases) 页面。
2.  您会找到两个可执行文件：
    - `DesktopCountdown.exe` (长期目标倒计时器)
    - `PomodoroTimer.exe` (番茄钟与短期计时器)
3.  下载您需要的一个或两个，双击运行，无需安装！

### 对于开发者

1. 克隆本仓库：

   ```bash
   git clone https://github.com/nfachenxi/DesktopCountdown.git
   ```

2. 进入项目目录并安装依赖：

   ```bash
   cd DesktopCountdown
   pip install -r requirements.txt
   ```

3. 根据需要运行不同的版本：

   ```bash
   # 运行长期倒计时器
   python src/countdown_app.py
   
   # 运行番茄钟
   python src/pomodoro_timer.py
   ```

---

## 📦 如何打包

本项目使用 `PyInstaller` 进行打包。请为每个版本分别执行打包命令。

1. 确保已安装 `PyInstaller`: `pip install pyinstaller`

2. 在项目根目录运行以下命令：

   **打包倒计时器:**

   ```bash
   pyinstaller --onefile --windowed --name "DesktopCountdown" --icon="src/assets/icon.ico" --add-data "src/assets;assets" src/countdown_app.py
   ```

   **打包番茄钟:**

   ```bash
   pyinstaller --onefile --windowed --name "PomodoroTimer" --icon="src/assets/icon.ico" --add-data "src/assets;assets" src/pomodoro_timer.py
   ```

3. 打包好的 `.exe` 文件会出现在 `dist` 文件夹中。

---

## 📜 开源许可证

本项目采用 [MIT License](LICENSE) 开源。
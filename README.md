# 桌面倒计时小组件 (Desktop Countdown Widget)

一个简洁、美观、可常驻桌面的翻牌式倒计时小工具。

![App Screenshot](https://image.nfasystem.top/img-nfa/2025%2F08%2F7b7cee12e8586eb9556352915fe7cc1d.ext.png)

## ✨ 功能特性

- **翻牌式倒计时**：以 `xxx天:xx时:xx分:xx秒` 的经典翻牌动画形式展示时间流逝。
- **多目标管理**：通过设置界面可以添加、修改、删除多个倒计时目标。
- **智能目标切换**：自动将时间上最接近的未到期目标作为当前倒计时。
- **任务详情速览**：双击主界面可弹出悬浮窗，查看当前目标的详细描述。
- **高度可定制**：
    - 支持窗口置顶/取消置顶。
    - 支持开机自启动。
    - 鼠标左键拖动窗口位置。
- **数据持久化**：所有目标数据都将保存在本地，关闭程序不丢失。

## 🚀 如何使用

### 对于普通用户

1.  前往 [Releases](https://github.com/nfachenxi/DesktopCountdown/releases) 页面。
2.  下载最新的 `.exe` 可执行文件。
3.  双击运行，无需安装！

### 对于开发者

1.  克隆本仓库：
    ```bash
    git clone https://github.com/nfachenxi/DesktopCountdown.git
    ```
2.  进入项目目录：
    ```bash
    cd DesktopCountdown
    ```
3.  安装依赖：
    ```bash
    pip install -r requirements.txt
    ```
4.  运行程序：
    ```bash
    python src/countdown_app.py
    ```

## 📦 如何打包

本项目使用 `PyInstaller` 进行打包。

1.  确保已安装 `PyInstaller`: `pip install pyinstaller`
2.  在项目根目录运行以下命令：
    ```bash
    pyinstaller --onefile --windowed --name "DesktopCountdown" --icon="src/assets/icon.ico" --add-data "src/assets;assets" src/countdown_app.py
    ```
3.  打包好的 `.exe` 文件会出现在 `dist` 文件夹中。
  

## 📜 开源许可证

本项目采用 [MIT License](LICENSE) 开源。
# ShareMouse Pad 📱🖱️

**ShareMouse Pad** 是一个轻量级、无依赖、支持局域网互联的 PC/iPad 键鼠与剪贴板共享工具。只需要通过局域网连接，即可把你的 iPad（或手机）变成一台拥有原生体验的高级触控板，同时支持双向剪贴板同步。

---

## 🌟 核心特性 (Features)

- **🚀 零延迟触控算法**：采用相对位移（Delta X/Y）传输配合 `requestAnimationFrame` 防抖节流优化，杜绝绝对坐标带来的瞬间跳动。支持触摸板丝滑加速。
- **📋 双向剪贴板同步**：电脑复制，iPad 秒级粘贴；iPad 上打字，瞬间发送进 PC 剪贴板。
- **🛡️ 局域网安全加密**：服务端每次启动会自动生成四位长随机 PIN 码，只有输入正确的验证码才能握手建立 WebSocket 连接。
- **✨ 原生 App 体验**：使用现代 Web API，暗黑模式 UI 设计。你可以将网页一键添加到 iPad 桌面，没有地址栏，完全沉入全屏。
- **📦 极客单文件收纳**：内置 `build.py` 一键全自动打包流程，将 HTML/JS 和 Python 服务端统一封入单一 `.exe`，并且没有前台黑框 (`--noconsole`)，纯净好用。

---

## 🛠️ 如何开始 (Getting Started)

### 1. 环境准备 (安装依赖)

#### 选项 A：标准 Python 安装
如果你有原生的 Python 环境，直接在终端中双击运行桌面上的批处理脚本，即可自动装好所有组件包：
```bash
setup.bat
```

#### 选项 B：Conda / Anaconda 用户 (重要)
因为双击 `.bat` 脚本会导致 Conda 的环境变量丢失失效，请通过专用的 Anaconda 终端执行：
1. 搜索并打开系统里的 **Anaconda Prompt**。
2. 使用 `cd` 命令进入本工具所在文件夹 (例如：`cd Desktop\sharemouse`)。
3. 直接在黑框终端复制下方指令手动安装依赖包：
```bash
pip install fastapi uvicorn websockets pyautogui pyperclip qrcode pyinstaller pillow
```
*(上述包会自动安装到你的 active conda 环境里)*

### 2. 编译打包与建联 (一键流)
运行一键编译与启动脚本：
```bash
python build.py
```
这将会执行以下动作：
1. **PyInstaller** 会自动执行收集，将 `server.py` 代码与 `index.html` 缝合并生成出一个 **`dist/ShareMouseServer.exe`** 的独立外卖小包。
2. 终将自动弹出连接用**专属二维码**。

### 3. iPad 进行连接 (超凡体验)
1. 你的 PC 后台会弹出 `MessageBox` 提示框，包含当面局域网 **IP地址** 和你的**动态 4位 PIN 码**。
2. 打开 iPad 摄像头**扫描生成的二维码**跳转到浏览器（或直接输入 IP 地址如 `http://192.168.1.100:8000`）。
3. **[极其推荐]** 👉 点击 Safari 底底部的 **分享按钮** -> 选择 **“添加到主屏幕”**。
4. 在桌面点击 ShareMouse 图标进入工具，按提示输入弹窗里的 PIN 码，开启丝滑共享。

---

## 📄 目录结构详情

```text
.
├── server.py      # 服务端核心逻辑 (运行 FastAPI、WebSocket路由、PyAutoGUI操控、剪贴板监听线程)
├── index.html     # iPad 客户端界面 (纯原生 HTML/JS/CSS，监听 TouchEvent)
├── build.py       # 智能自动化构建脚本，输出二维码及打包指令
├── setup.bat      # pip 环境库依赖一键包
└── README.md      # 项目说明文档
```

## ⚠️ 注意事项 / Troubleshooting
* 务必保证在局域网的环境下使用体验最佳，不要跨路由网段（否则电脑上生成的内网 IP 扫了也白搭）。
* 运行时，若你不需要将他打包为 EXE 分发给其他人，你也可以跳过打包步骤，直接在终端中以命令 `python server.py` 直接临时启动验证功能。
* 工具中 `pyautogui.FAILSAFE = False`，请关闭该工具后再退出程序，防止移动鼠标到角落产生误触异常。

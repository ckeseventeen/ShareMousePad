import os
import socket
import qrcode
import PyInstaller.__main__

def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def build():
    print("🚀 Starting ShareMouse packaging process...")
    # 1. 自动打包 EXE
    # Use ; for Windows path separation in --add-data
    separator = ';' if os.name == 'nt' else ':'
    add_data_param = f'index.html{separator}.'
    
    PyInstaller.__main__.run([
        'server.py',
        '--onefile',
        '--noconsole',
        f'--add-data={add_data_param}',
        '--name=ShareMouseServer',
        '--exclude-module=PyQt5',
        '--exclude-module=PyQt6',
        '--exclude-module=PySide2',
        '--exclude-module=PySide6'
    ])
    
    # 2. 生成 iPad 连接二维码
    ip = get_ip()
    url = f"http://{ip}:8000"
    print("\n" + "="*50)
    print("✅ Build Complete! Executive saved in the 'dist' folder.")
    print(f"🔗 iPad Please scan this QR code to connect: {url}")
    print("="*50 + "\n")
    
    qr = qrcode.make(url)
    qr.show()

if __name__ == "__main__":
    build()

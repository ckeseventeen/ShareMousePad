import os
import sys

# Crucial fix for PyInstaller --noconsole + Uvicorn combinations
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

import json
import random
import socket
import asyncio
import threading
import pyautogui
import pyperclip
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

# Disable failsafe to prevent crashes if mouse hits screen corners
pyautogui.FAILSAFE = False

app = FastAPI()

# Security: Generate a random 4-digit PIN every runtime
PIN = str(random.randint(1000, 9999))
active_connections = set()
current_clipboard = ""

def get_resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def get_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

@app.on_event("startup")
async def startup_event():
    # Background task to monitor PC clipboard changes
    asyncio.create_task(clipboard_monitor())
    
    # Show the alert dynamically so user can find the PIN
    # Placed in a daemon thread so it doesn't block FastAPI startup
    def show_alert():
        ip = get_ip()
        pyautogui.alert(text=f"Server is running!\nIP URI: http://{ip}:8000\nPIN Code: {PIN}\n\nKeep this tool running in background.", title="ShareMouse pad")
    
    threading.Thread(target=show_alert, daemon=True).start()

async def clipboard_monitor():
    global current_clipboard
    while True:
        try:
            new_clip = await asyncio.to_thread(pyperclip.paste)
            if new_clip and new_clip != current_clipboard:
                current_clipboard = new_clip
                disconnected = set()
                for ws in active_connections:
                    try:
                        await ws.send_json({"type": "clipboard_update", "content": current_clipboard})
                    except:
                        disconnected.add(ws)
                active_connections.difference_update(disconnected)
        except Exception:
            pass
        await asyncio.sleep(1.0)

@app.get("/")
async def get_index():
    path = get_resource_path("index.html")
    try:
        with open(path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>index.html not found. Check PyInstaller add-data config.</h1>", status_code=404)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    authenticated = False
    
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            
            if not authenticated:
                if msg.get("type") == "auth" and msg.get("pin") == PIN:
                    authenticated = True
                    active_connections.add(websocket)
                    await websocket.send_json({"type": "auth_result", "success": True})
                    
                    # Sync initial clipboard to iPad
                    try:
                        clip = await asyncio.to_thread(pyperclip.paste)
                        if clip:
                            await websocket.send_json({"type": "clipboard_update", "content": clip})
                    except:
                        pass
                else:
                    await websocket.send_json({"type": "auth_result", "success": False})
                    await websocket.close()
                    break
            else:
                mtype = msg.get("type")
                if mtype == "move":
                    dx = msg.get("dx", 0)
                    dy = msg.get("dy", 0)
                    # Use asyncio.to_thread to prevent blocking the event loop for too long
                    await asyncio.to_thread(pyautogui.moveRel, dx, dy, _pause=False)
                elif mtype == "click":
                    await asyncio.to_thread(pyautogui.click, _pause=False)
                elif mtype == "clipboard_set":
                    content = msg.get("content", "")
                    global current_clipboard
                    current_clipboard = content
                    await asyncio.to_thread(pyperclip.copy, content)
    except WebSocketDisconnect:
        if websocket in active_connections:
            active_connections.remove(websocket)
    except Exception:
        if websocket in active_connections:
            active_connections.remove(websocket)

if __name__ == "__main__":
    import uvicorn
    # Important: run without workers because --onefile multiprocessing has edge cases
    uvicorn.run(app, host="0.0.0.0", port=8000, log_config=None)

import asyncio
import base64
import io
import json
import os
import random
import socket
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

import pyautogui
import qrcode
import websockets
from pynput.keyboard import Controller as KbController, Key
from pynput.mouse import Button, Controller as MouseController

# Disable PyAutoGUI pauses for zero-lag control
pyautogui.PAUSE = 0
pyautogui.FAILSAFE = False

WS_PORT = int(os.environ.get("RMP_WS_PORT", "8765"))
HTTP_PORT = int(os.environ.get("RMP_HTTP_PORT", "8766"))
SERVER_PIN = os.environ.get("RMP_PIN", f"{random.randint(0, 9999):04d}")

mouse = MouseController()
kb = KbController()

SPECIAL_KEYS = {
    "esc": Key.esc,
    "enter": Key.enter,
    "backspace": Key.backspace,
    "space": Key.space,
    "tab": Key.tab,
    "win": Key.cmd,
    "delete": Key.delete,
    "up": Key.up,
    "down": Key.down,
    "left": Key.left,
    "right": Key.right,
    "home": Key.home,
    "end": Key.end,
    "pageup": Key.page_up,
    "pagedown": Key.page_down,
}

MOD_KEYS = {
    "ctrl": Key.ctrl,
    "alt": Key.alt,
    "shift": Key.shift,
    "win": Key.cmd,
}

MEDIA_MAP = {
    "vol_up": "volumeup",
    "vol_down": "volumedown",
    "mute": "volumemute",
    "play_pause": "playpause",
    "next": "nexttrack",
    "prev": "prevtrack",
}


def get_local_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except Exception:
        return "127.0.0.1"
    finally:
        s.close()


def make_qr_base64(payload: str) -> str:
    qr = qrcode.QRCode(border=2, box_size=8)
    qr.add_data(payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f172a", back_color="#ffffff")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def start_qr_page(ip: str, pin: str, payload: str):
    qr_b64 = make_qr_base64(payload)
    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Remote Mouse Pro — Pairing</title>
<style>
  body {{ margin:0; font-family:Segoe UI,sans-serif; background:#0f172a; color:#f8fafc;
         display:flex; align-items:center; justify-content:center; height:100vh; }}
  .card {{ background:#162033; border:1px solid #26344b; border-radius:20px; padding:28px;
          text-align:center; width:340px; box-shadow:0 20px 50px rgba(0,0,0,.45); }}
  h1 {{ margin:0 0 6px 0; font-size:20px; }}
  p {{ margin:0 0 18px 0; font-size:13px; color:#94a3b8; }}
  .qr {{ background:#fff; padding:12px; border-radius:14px; display:inline-block; }}
  .qr img {{ display:block; width:210px; height:210px; }}
  .info {{ margin-top:16px; background:#0b1220; border:1px solid #26344b; border-radius:12px;
          padding:12px; font-size:14px; line-height:1.7; }}
  .pin {{ color:#38bdf8; font-weight:700; font-size:20px; letter-spacing:4px; }}
</style>
</head>
<body>
  <div class="card">
    <h1>Remote Mouse Pro</h1>
    <p>Open the Android app & scan this QR code on the same Wi-Fi network.</p>
    <div class="qr"><img src="data:image/png;base64,{qr_b64}" alt="QR Code" /></div>
    <div class="info">
      <div>IP: <b>{ip}</b> &nbsp;|&nbsp; Port: <b>{WS_PORT}</b></div>
      <div>PIN: <span class="pin">{pin}</span></div>
    </div>
  </div>
</body>
</html>"""

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html.encode("utf-8"))

        def log_message(self, format, *args):
            pass

    server = HTTPServer(("127.0.0.1", HTTP_PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()


def handle_command(msg: dict):
    t = msg.get("t")
    if t == "m":
        mouse.move(int(msg.get("dx", 0)), int(msg.get("dy", 0)))
    elif t == "s":
        dy = int(msg.get("dy", 0))
        if dy != 0:
            pyautogui.scroll(dy * 2)
    elif t == "c":
        btn = Button.right if msg.get("b") == "right" else Button.left
        mouse.click(btn, 1)
    elif t == "md":
        btn = Button.right if msg.get("b") == "right" else Button.left
        mouse.press(btn)
    elif t == "mu":
        btn = Button.right if msg.get("b") == "right" else Button.left
        mouse.release(btn)
    elif t == "k":
        key_name = str(msg.get("k", "")).lower()
        key = SPECIAL_KEYS.get(key_name)
        if key is not None:
            kb.press(key)
            kb.release(key)
    elif t == "text":
        text = str(msg.get("s", ""))
        if text:
            kb.type(text)
    elif t == "combo":
        parts = [p.strip().lower() for p in str(msg.get("c", "")).split("+") if p.strip()]
        mods = [MOD_KEYS[p] for p in parts[:-1] if p in MOD_KEYS]
        last = parts[-1] if parts else ""
        for m in mods:
            kb.press(m)
        try:
            if last in SPECIAL_KEYS:
                kb.press(SPECIAL_KEYS[last])
                kb.release(SPECIAL_KEYS[last])
            elif last:
                kb.press(last)
                kb.release(last)
        finally:
            for m in reversed(mods):
                kb.release(m)
    elif t == "media":
        action = MEDIA_MAP.get(str(msg.get("a", "")))
        if action:
            pyautogui.press(action)


async def client_handler(ws):
    # Enable TCP_NODELAY for ultra-low Wi-Fi latency
    sock = ws.transport.get_extra_info("socket")
    if sock is not None:
        try:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            pass

    authed = False
    client_addr = ws.remote_address
    try:
        async for raw in ws:
            try:
                msg = json.loads(raw)
            except Exception:
                continue

            if not authed:
                if msg.get("t") == "auth" and str(msg.get("pin", "")).strip() == SERVER_PIN:
                    authed = True
                    print(f"[+] Connected & Authenticated: {client_addr}")
                    await ws.send(json.dumps({"t": "auth_ok"}))
                else:
                    print(f"[!] Rejected invalid PIN from: {client_addr}")
                    await ws.send(json.dumps({"t": "auth_fail"}))
                    await ws.close()
                    return
                continue

            if msg.get("t") == "ping":
                await ws.send(json.dumps({"t": "pong"}))
                continue

            handle_command(msg)
    except websockets.ConnectionClosed:
        pass
    finally:
        if authed:
            print(f"[-] Disconnected: {client_addr}")


async def main():
    ip = get_local_ip()
    payload = f"rmp://{ip}:{WS_PORT}?pin={SERVER_PIN}"
    start_qr_page(ip, SERVER_PIN, payload)

    print("=" * 52)
    print("  Remote Mouse & Keyboard Pro — Windows PC Server")
    print("=" * 52)
    print(f"  Local IP   : {ip}")
    print(f"  WS Port    : {WS_PORT}")
    print(f"  4-Digit PIN: {SERVER_PIN}")
    print(f"  Pairing QR : http://127.0.0.1:{HTTP_PORT}")
    print("=" * 52)

    qr = qrcode.QRCode(border=1)
    qr.add_data(payload)
    qr.make(fit=True)
    qr.print_ascii(invert=True)

    if os.environ.get("RMP_NO_BROWSER") != "1":
        threading.Timer(0.6, lambda: webbrowser.open(f"http://127.0.0.1:{HTTP_PORT}")).start()

    print("\nServer running... Press Ctrl+C to stop.\n")
    async with websockets.serve(client_handler, "0.0.0.0", WS_PORT, ping_interval=None):
        await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer stopped.")

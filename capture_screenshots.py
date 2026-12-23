import asyncio
import json
import base64
import urllib.request
import subprocess
import time
from pathlib import Path
import websockets

SCREENSHOT_DIR = Path("/Users/harikumar/Desktop/mislenius/talent-sprint/assets/screenshots")
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

async def send_cdp(ws, method, params=None):
    msg_id = getattr(send_cdp, "_id", 0) + 1
    send_cdp._id = msg_id
    payload = {"id": msg_id, "method": method, "params": params or {}}
    await ws.send(json.dumps(payload))
    while True:
        resp = json.loads(await ws.recv())
        if resp.get("id") == msg_id:
            return resp.get("result", {})

async def capture():
    chrome_proc = subprocess.Popen([
        CHROME_BIN,
        "--headless=new",
        "--remote-debugging-port=9222",
        "--user-data-dir=/tmp/chrome_rag_profile",
        "about:blank"
    ])
    try:
        # Wait for DevTools port to open
        for _ in range(20):
            try:
                urllib.request.urlopen("http://localhost:9222/json/version", timeout=1)
                break
            except Exception:
                await asyncio.sleep(0.3)
        
        # 1. Create new target
        req = urllib.request.Request("http://localhost:9222/json/new?http://localhost:8501", method="PUT")
        with urllib.request.urlopen(req) as resp:
            target = json.loads(resp.read().decode())
        
        ws_url = target["webSocketDebuggerUrl"]
        async with websockets.connect(ws_url, max_size=25_000_000) as ws:
            await send_cdp(ws, "Page.enable")
            await send_cdp(ws, "DOM.enable")
            await send_cdp(ws, "Emulation.setDeviceMetricsOverride", {
                "width": 1400,
                "height": 920,
                "deviceScaleFactor": 1.5,
                "mobile": False
            })

            # Wait for Streamlit app to load
            print("Waiting for Streamlit main header to mount...")
            for i in range(60):
                await asyncio.sleep(0.5)
                res = await send_cdp(ws, "Runtime.evaluate", {
                    "expression": "document.querySelector('.main-header') !== null"
                })
                if res.get("result", {}).get("value") is True:
                    print(f"Mounted after {i * 0.5:.1f}s")
                    break
            
            await asyncio.sleep(3)

            # Tab 1: Click sample query button
            print("Clicking sample query button...")
            await send_cdp(ws, "Runtime.evaluate", {
                "expression": """(() => {
                    const buttons = Array.from(document.querySelectorAll('button'));
                    const btn = buttons.find(b => b.innerText.includes('How many days'));
                    if (btn) { btn.click(); return true; }
                    return false;
                })()"""
            })

            # Wait for retrieval results to appear
            print("Waiting for retrieval results...")
            for _ in range(60):
                await asyncio.sleep(0.5)
                res = await send_cdp(ws, "Runtime.evaluate", {
                    "expression": "document.body.innerText.includes('Retrieved Context Chunks') && !document.body.innerText.includes('Searching vector database')"
                })
                if res.get("result", {}).get("value") is True:
                    print("Results fully rendered!")
                    break
            
            await asyncio.sleep(2)

            # Capture Tab 1 Screenshot
            shot1 = await send_cdp(ws, "Page.captureScreenshot", {"format": "png"})
            (SCREENSHOT_DIR / "01_streamlit_query_tab.png").write_bytes(base64.b64decode(shot1["data"]))
            print("Saved 01_streamlit_query_tab.png")

            # Tab 2: Click Architecture tab
            print("Clicking Architecture tab...")
            await send_cdp(ws, "Runtime.evaluate", {
                "expression": """(() => {
                    const tabs = Array.from(document.querySelectorAll('button[role=\"tab\"], div[role=\"tab\"]'));
                    const tab = tabs.find(t => t.innerText.includes('Architecture'));
                    if (tab) { tab.click(); return true; }
                    return false;
                })()"""
            })
            await asyncio.sleep(2)
            shot2 = await send_cdp(ws, "Page.captureScreenshot", {"format": "png"})
            (SCREENSHOT_DIR / "02_streamlit_architecture_tab.png").write_bytes(base64.b64decode(shot2["data"]))
            print("Saved 02_streamlit_architecture_tab.png")

            # Tab 3: Click Evaluation tab
            print("Clicking Evaluation tab...")
            await send_cdp(ws, "Runtime.evaluate", {
                "expression": """(() => {
                    const tabs = Array.from(document.querySelectorAll('button[role=\"tab\"], div[role=\"tab\"]'));
                    const tab = tabs.find(t => t.innerText.includes('Evaluation'));
                    if (tab) { tab.click(); return true; }
                    return false;
                })()"""
            })
            await asyncio.sleep(2)
            shot3 = await send_cdp(ws, "Page.captureScreenshot", {"format": "png"})
            (SCREENSHOT_DIR / "03_streamlit_evaluation_tab.png").write_bytes(base64.b64decode(shot3["data"]))
            print("Saved 03_streamlit_evaluation_tab.png")

        print("All UI screenshots captured successfully!")
    finally:
        chrome_proc.terminate()
        chrome_proc.wait()

if __name__ == "__main__":
    asyncio.run(capture())

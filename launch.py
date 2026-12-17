import threading
import time
import urllib.request
import webbrowser
import uvicorn


def ready():
    try:
        with urllib.request.urlopen(
            "http://127.0.0.1:8095/health", timeout=1
        ) as response:
            return b"classifier" in response.read()
    except OSError:
        return False


def open_dashboard():
    for _ in range(90):
        if ready():
            webbrowser.open("http://127.0.0.1:8095")
            return
        time.sleep(1)


if __name__ == "__main__":
    if ready():
        open_dashboard()
    else:
        threading.Thread(target=open_dashboard, daemon=True).start()
        uvicorn.run("src.main:app", host="127.0.0.1", port=8095)

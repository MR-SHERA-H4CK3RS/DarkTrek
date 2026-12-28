"""Consent-based browser diagnostics with the official ngrok JavaScript SDK."""
import os
import queue
import shutil
import subprocess
import threading
from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.serving import make_server


PROJECT_ROOT = Path(__file__).resolve().parent.parent
TUNNEL_SCRIPT = PROJECT_ROOT / "scripts" / "ngrok_tunnel.js"


class DiagnosticsServer:
    """Run Flask locally and expose it through the project-installed ngrok SDK."""

    def __init__(self, authtoken: str, port: int = 8080):
        self.authtoken = authtoken
        self.port = port
        self.server = None
        self.server_thread = None
        self.tunnel_process = None
        self.public_url = None
        self.running = False

        self.app = Flask(
            __name__,
            template_folder=str(PROJECT_ROOT / "templates"),
        )
        # The Flask server binds only to loopback; requests are expected through ngrok.
        self.app.wsgi_app = ProxyFix(
            self.app.wsgi_app, x_for=1, x_proto=1, x_host=1
        )
        self._register_routes()

    def _register_routes(self):
        @self.app.get("/")
        def index():
            return render_template("diagnostic.html")

        @self.app.post("/submit-diagnostics")
        def submit_diagnostics():
            payload = request.get_json(silent=True) or {}
            if payload.get("consent") is not True:
                return jsonify({
                    "ok": False,
                    "error": "Explicit consent is required."
                }), 400

            visitor_ip = request.remote_addr or "Unavailable"
            user_agent = request.headers.get("User-Agent", "Unavailable")[:400]
            screen = payload.get("screen", {})
            if not isinstance(screen, dict):
                screen = {}

            result = {
                "public_ip": visitor_ip,
                "battery_percent": _safe_int(payload.get("battery_percent")),
                "screen_size": {
                    "width": _safe_int(screen.get("width")),
                    "height": _safe_int(screen.get("height")),
                },
                "browser_type": user_agent,
            }

            print("\n" + "=" * 62, flush=True)
            print(" BLACKTRACK • CONSENTED BROWSER DIAGNOSTICS", flush=True)
            print("=" * 62, flush=True)
            print(f" Public IP       : {result['public_ip']}", flush=True)
            battery = result["battery_percent"]
            print(f" Battery         : {battery if battery is not None else 'Unavailable'}", flush=True)
            print(
                f" Screen size     : {result['screen_size']['width']} x "
                f"{result['screen_size']['height']}",
                flush=True,
            )
            print(f" Browser / UA    : {result['browser_type']}", flush=True)
            print("=" * 62 + "\n", flush=True)

            return jsonify({
                "ok": True,
                "message": "Diagnostics received. You may close this page."
            })

        @self.app.get("/health")
        def health():
            return jsonify({"status": "online"})

    def _start_tunnel(self):
        node = shutil.which("node") or shutil.which("nodejs")
        if not node:
            raise RuntimeError(
                "Node.js was not found. Install Node.js, then run `npm install` "
                "inside the BlackTrack folder."
            )
        if not (PROJECT_ROOT / "node_modules" / "@ngrok" / "ngrok").exists():
            raise RuntimeError(
                "The project ngrok SDK is not installed. From the BlackTrack "
                "folder, run `npm install`, then start BlackTrack again."
            )
        if not TUNNEL_SCRIPT.is_file():
            raise RuntimeError(f"Missing tunnel helper: {TUNNEL_SCRIPT}")

        child_env = os.environ.copy()
        child_env["NGROK_AUTHTOKEN"] = self.authtoken

        self.tunnel_process = subprocess.Popen(
            [node, str(TUNNEL_SCRIPT), str(self.port)],
            cwd=str(PROJECT_ROOT),
            env=child_env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )

        output_queue = queue.Queue()

        def read_output():
            try:
                for line in self.tunnel_process.stdout:
                    output_queue.put(line.rstrip())
            finally:
                output_queue.put(None)

        threading.Thread(target=read_output, daemon=True).start()

        try:
            while True:
                try:
                    line = output_queue.get(timeout=60)
                except queue.Empty:
                    raise RuntimeError(
                        "Timed out while waiting for ngrok. Check your internet "
                        "connection and Authtoken."
                    )

                if line is None:
                    code = self.tunnel_process.poll()
                    raise RuntimeError(
                        f"ngrok helper exited before creating a tunnel "
                        f"(exit code: {code}). Check the Node.js/ngrok setup."
                    )

                if line.startswith("BLACKTRACK_URL="):
                    return line.split("=", 1)[1].strip()

                if line.startswith("BLACKTRACK_ERROR="):
                    raise RuntimeError(line.split("=", 1)[1].strip())

                if line:
                    print(f"[ngrok] {line}", flush=True)
        except Exception:
            self._stop_tunnel()
            raise

    def start(self):
        if self.running:
            return
        if not self.authtoken:
            raise ValueError("An ngrok Authtoken is required.")

        self.server = make_server(
            "127.0.0.1", self.port, self.app, threaded=True
        )
        self.server_thread = threading.Thread(
            target=self.server.serve_forever, daemon=True
        )
        self.server_thread.start()

        try:
            self.public_url = self._start_tunnel()
            self.running = True
        except Exception:
            self._stop_local_server()
            raise
        finally:
            # Do not keep the token in the Python object after startup.
            self.authtoken = None

    def _stop_tunnel(self):
        process = self.tunnel_process
        self.tunnel_process = None
        if process is None:
            return

        try:
            if process.stdin and not process.stdin.closed:
                process.stdin.close()  # EOF tells the JS helper to close its listener.
            process.wait(timeout=10)
        except Exception:
            try:
                process.terminate()
                process.wait(timeout=5)
            except Exception:
                try:
                    process.kill()
                except Exception:
                    pass
        finally:
            for stream in (process.stdout, process.stdin):
                try:
                    if stream and not stream.closed:
                        stream.close()
                except Exception:
                    pass

    def _stop_local_server(self):
        if self.server is not None:
            try:
                self.server.shutdown()
            except Exception:
                pass
        if self.server_thread is not None:
            self.server_thread.join(timeout=3)
        self.server = None
        self.server_thread = None

    def stop(self):
        self._stop_tunnel()
        self._stop_local_server()
        self.public_url = None
        self.running = False


def _safe_int(value):
    try:
        number = int(value)
        return max(0, min(number, 20000))
    except (TypeError, ValueError):
        return None

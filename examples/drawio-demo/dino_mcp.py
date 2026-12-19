"""Minimal MCP client for Dino, used by the draw.io demo.

It starts `dino mcp`, performs the MCP handshake over stdio (newline-delimited
JSON-RPC 2.0), and calls Dino's tools exactly as an agent harness such as
Claude Code would. Only the Python standard library is used.
"""
import base64
import json
import subprocess
import time


class DinoBlocked(RuntimeError):
    """Dino paused or stopped, usually because the user touched the mouse or keyboard."""


class Dino:
    def __init__(self, exe="dino", headless=False):
        args = [exe, "mcp"] + (["--headless"] if headless else [])
        self.proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        self.next_id = 0
        info = self.request("initialize", {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "dino-drawio-demo", "version": "1"},
        })
        self.server = info.get("serverInfo", {})
        self.notify("notifications/initialized")

    def notify(self, method):
        self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method}) + "\n")
        self.proc.stdin.flush()

    def request(self, method, params=None):
        self.next_id += 1
        message = {"jsonrpc": "2.0", "id": self.next_id, "method": method}
        if params is not None:
            message["params"] = params
        self.proc.stdin.write(json.dumps(message) + "\n")
        self.proc.stdin.flush()
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError("dino closed its stdout")
            reply = json.loads(line)
            if reply.get("id") != self.next_id:
                continue
            if "error" in reply:
                error = reply["error"]
                if error.get("code") == -32001:
                    raise DinoBlocked(error.get("message", "blocked"))
                raise RuntimeError(f"{method}: {error}")
            return reply["result"]

    def tool(self, name, arguments=None):
        result = self.request("tools/call", {"name": name, "arguments": arguments or {}})
        text, image = {}, None
        for item in result.get("content", []):
            if item.get("type") == "text":
                text = json.loads(item["text"])
            elif item.get("type") == "image":
                image = base64.b64decode(item["data"])
        if result.get("isError"):
            raise RuntimeError(f"{name}: {text}")
        return text, image

    # Convenience wrappers around the MCP tools.
    def status(self):
        return self.tool("session_status")[0]

    def resume(self):
        return self.tool("session_resume")[0]

    def observe(self, monitor_id, max_size=(1600, 900), save_to=None):
        meta, png = self.tool("desktop_observe", {"monitor_id": monitor_id, "max_size": list(max_size)})
        if save_to and png:
            with open(save_to, "wb") as handle:
                handle.write(png)
        return meta

    def act(self, action):
        return self.tool("desktop_act", {"action": action})[0]

    def move(self, x, y):
        return self.act({"move": {"target": {"point": {"x": x, "y": y}}}})

    def click(self, x, y, count=1, button="left"):
        return self.act({"click": {"target": {"point": {"x": x, "y": y}}, "button": button, "count": count}})

    def drag(self, x1, y1, x2, y2):
        return self.act({"drag": {"from": {"point": {"x": x1, "y": y1}}, "to": {"point": {"x": x2, "y": y2}}}})

    def type(self, text):
        return self.act({"text": text})

    def key(self, *chord):
        return self.act({"key": {"chord": list(chord)}})

    def wait(self, seconds):
        whole = int(seconds)
        return self.act({"wait": {"secs": whole, "nanos": int((seconds - whole) * 1e9)}})

    def close(self):
        try:
            self.proc.stdin.close()
            self.proc.wait(timeout=10)
        except Exception:
            self.proc.kill()


def pause(seconds):
    """Let the viewer see what happened before the next step."""
    time.sleep(seconds)

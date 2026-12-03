"""Exercise the documented examples using an installed wlua CLI."""

import contextlib
import http.client
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import unittest


EXAMPLES = Path(__file__).resolve().parents[1]
CLI = ["cmd.exe", "/d", "/c", "wlua.cmd"] if os.name == "nt" else ["wlua"]


@contextlib.contextmanager
def running_app(name):
    with tempfile.TemporaryDirectory(prefix="wlua example ") as temporary:
        app = Path(temporary) / name
        shutil.copytree(EXAMPLES / name, app, ignore=shutil.ignore_patterns("run", "log"))
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        with (app / "conf/wlua.conf").open("a", encoding="utf-8") as config:
            config.write(f'\nwlua_app_http_host = "127.0.0.1"\nwlua_app_http_port = {port}\n')

        try:
            try:
                subprocess.run([*CLI, "start"], cwd=app, check=True, timeout=20)
                yield app, port
            finally:
                subprocess.run([*CLI, "stop"], cwd=app, check=True, timeout=20)
        except Exception:
            for name in ("server.log", "wlua.log"):
                log = app / "log" / name
                if log.is_file():
                    print(log.read_text(encoding="utf-8", errors="replace"), file=sys.stderr)
            raise


class Examples(unittest.TestCase):
    def request(self, port, path, *, method="GET", body=None, headers=None, status=200):
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        try:
            connection.request(method, path, body=body, headers=headers or {})
            response = connection.getresponse()
            payload = response.read()
            self.assertEqual(response.status, status, f"{method} {path}: {payload!r}")
            return response.headers, payload
        finally:
            connection.close()

    def test_hello(self):
        with running_app("hello") as (app, port):
            self.assertEqual(self.request(port, "/")[1], b"Hello wlua!")
            entry = app / "app/main.lua"
            entry.write_text(entry.read_text(encoding="utf-8").replace(
                "Hello wlua!", "Hello after reload!"), encoding="utf-8")
            subprocess.run([*CLI, "reload"], cwd=app, check=True, timeout=20)
            self.assertEqual(self.request(port, "/")[1], b"Hello after reload!")

    def test_methods(self):
        with running_app("methods") as (_, port):
            for method in ("GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"):
                with self.subTest(method=method):
                    text = f"some{method.lower()}"
                    headers, payload = self.request(port, f"/{text}", method=method)
                    self.assertEqual(payload, b"" if method == "HEAD" else text.encode("ascii"))
                    if method == "HEAD":
                        self.assertEqual(headers["Content-Length"], str(len(text)))

    def test_request(self):
        with running_app("request") as (app, port):
            _, payload = self.request(port, "/users/42?name=Ada")
            self.assertEqual(json.loads(payload), {"id": "42", "name": "Ada"})
            for media_type, body in (
                ("application/x-www-form-urlencoded", b"value=hello+world"),
                ("application/json", b'{"value":"hello world"}'),
            ):
                _, payload = self.request(port, "/echo/42?name=Ada", method="POST",
                                          body=body, headers={"Content-Type": media_type})
                self.assertEqual(json.loads(payload), {"id": "42", "name": "Ada", "value": "hello world"})
            data = (app / "app/main.lua").read_bytes()
            _, payload = self.request(port, "/upload", method="POST", body=data,
                                      headers={"Content-Type": "application/octet-stream"})
            self.assertEqual(json.loads(payload), {"bytes": len(data)})

    def test_routing(self):
        with running_app("routing") as (_, port):
            self.assertEqual(self.request(port, "/api/items/42")[1], b"before,group,42,after")
            self.assertEqual(self.request(port, "/api/blocked", status=403)[1], b"before,group,blocked,after")

    def test_files(self):
        with running_app("files") as (app, port):
            for route, asset in (("/readme.txt", "readme.txt"), ("/report", "readme.txt"),
                                 ("/files/hello.txt", "assets/hello.txt")):
                self.assertEqual(self.request(port, route)[1], (app / "static" / asset).read_bytes())
            contents = b"first\r\nsecond\x1a\x00"
            (app / "static/assets/raw.bin").write_bytes(contents)
            self.assertEqual(self.request(port, "/files/raw.bin")[1], contents)

    def test_cookies(self):
        with running_app("cookies") as (_, port):
            headers, payload = self.request(port, "/set")
            self.assertEqual(payload, b"Cookie set")
            cookie = headers["Set-Cookie"].split(";", 1)[0]
            self.assertEqual(cookie, "theme=dark")
            self.assertEqual(self.request(port, "/get", headers={"Cookie": cookie})[1], b"dark")

    def test_skynet(self):
        with running_app("skynet") as (_, port):
            initial = json.loads(self.request(port, "/ticks")[1])["ticks"]
            deadline = time.monotonic() + 5
            while time.monotonic() < deadline:
                if json.loads(self.request(port, "/ticks")[1])["ticks"] > initial:
                    return
                time.sleep(0.1)
            self.fail("Skynet timer did not advance")


if __name__ == "__main__":
    unittest.main(verbosity=2)

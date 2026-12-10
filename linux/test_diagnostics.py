"""Read-only diagnostics tests for the NeoOS Linux bridge.

Run with: python3 -m unittest discover -s linux -p 'test_*.py' -v
"""
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

import bridge
import diagnostics


class DiagnosticsCollectorTests(unittest.TestCase):
    def test_returns_platform_runtime_and_disk_fields(self):
        usage = type("Usage", (), {"total": 1000, "used": 250, "free": 750})()
        with patch.object(diagnostics.platform, "system", return_value="Linux"), \
             patch.object(diagnostics.platform, "python_version", return_value="3.test"), \
             patch.object(diagnostics.shutil, "disk_usage", return_value=usage), \
             patch.object(diagnostics.shutil, "which", return_value=None):
            result = diagnostics.collect_diagnostics("/")

        self.assertTrue(result["ok"])
        self.assertEqual(result["service"], "neoos-linux")
        self.assertEqual(result["runtime"]["platform"], "Linux")
        self.assertEqual(result["runtime"]["python"], "3.test")
        self.assertEqual(result["disk"], {
            "path": "/", "available": True, "total_bytes": 1000,
            "used_bytes": 250, "free_bytes": 750, "used_percent": 25.0,
        })
        self.assertFalse(result["capabilities"]["docker_cli_available"])

    def test_disk_errors_are_reported_without_crashing(self):
        with patch.object(diagnostics.shutil, "disk_usage", side_effect=PermissionError()), \
             patch.object(diagnostics.shutil, "which", return_value="/usr/bin/docker"):
            result = diagnostics.collect_diagnostics("/restricted")

        self.assertFalse(result["disk"]["available"])
        self.assertEqual(result["disk"]["path"], "/restricted")
        self.assertEqual(result["disk"]["error"], "PermissionError")
        self.assertTrue(result["capabilities"]["docker_cli_available"])

    def test_used_percent_is_zero_for_empty_filesystem(self):
        usage = type("Usage", (), {"total": 0, "used": 0, "free": 0})()
        with patch.object(diagnostics.shutil, "disk_usage", return_value=usage), \
             patch.object(diagnostics.shutil, "which", return_value=None):
            result = diagnostics.collect_diagnostics("/")
        self.assertEqual(result["disk"]["used_percent"], 0.0)


class DiagnosticsEndpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), bridge.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = "http://127.0.0.1:%s" % cls.server.server_port

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def request(self, path, method="GET", body=None):
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = Request(self.base_url + path, data=data, method=method)
        try:
            response = urlopen(request, timeout=2)
        except HTTPError as error:
            response = error
        return response.status, json.loads(response.read().decode("utf-8"))

    def test_diagnostics_endpoint_returns_read_only_report(self):
        status, payload = self.request("/diagnostics")
        self.assertEqual(status, 200)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["service"], "neoos-linux")
        self.assertIn("disk", payload)
        self.assertIn("runtime", payload)
        self.assertIn("capabilities", payload)

    def test_unknown_get_route_stays_not_found(self):
        status, payload = self.request("/not-a-route")
        self.assertEqual(status, 404)
        self.assertFalse(payload["ok"])

    def test_command_execution_remains_disabled_without_token(self):
        with patch.object(bridge, "BRIDGE_TOKEN", ""):
            status, payload = self.request("/exec", method="POST", body={"command": "id"})
        self.assertEqual(status, 503)
        self.assertFalse(payload["ok"])
        self.assertIn("disabled", payload["error"])


if __name__ == "__main__":
    unittest.main()

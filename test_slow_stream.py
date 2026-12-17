"""Local-only regression test for delayed HTTP response bodies."""
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from stream_checker import check


class SlowHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        try:
            self.wfile.write(b"#EXTM3U\n")
            self.wfile.flush()
            time.sleep(0.6)
            self.wfile.write(b"#EXT-X-ENDLIST\n")
        except OSError:
            pass

    def log_message(self, *args):
        pass


class SlowStreamTests(unittest.TestCase):
    def test_delayed_body_reports_timeout(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), SlowHandler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                result = check("http://127.0.0.1:%d/" % server.server_port, 0.2)
                self.assertEqual(result.get("error"), "timeout")
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()

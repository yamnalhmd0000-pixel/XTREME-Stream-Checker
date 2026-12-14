import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from stream_checker import check

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/missing":
            self.send_error(404)
            return
        body = b"#EXTM3U\n#EXT-X-VERSION:3\n"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *args):
        pass

class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:" + str(self.server.server_port)
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
    def test_available(self):
        result = check(self.base)
        self.assertEqual(result["status"], 200)
        self.assertEqual(result["format"], "HLS")
    def test_missing(self):
        self.assertEqual(check(self.base+"/missing")["error"], "HTTPError")
    def test_invalid_scheme(self):
        self.assertEqual(check("file:///etc/passwd")["error"], "ValueError")

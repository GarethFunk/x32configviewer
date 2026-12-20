"""Local test server that behaves like GitHub Pages: no folder listings.
Run:  python3 serve.py   then open http://localhost:8000/
"""
import http.server, socketserver

class Handler(http.server.SimpleHTTPRequestHandler):
    def list_directory(self, path):
        self.send_error(404, "No directory listing (like GitHub Pages)")
        return None
    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

with socketserver.TCPServer(("", 8000), Handler) as s:
    print("Serving on http://localhost:8000/  (Ctrl+C to stop)")
    s.serve_forever()

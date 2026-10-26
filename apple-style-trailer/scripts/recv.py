"""Tiny localhost receiver: the ChatGPT page POSTs generated images here (body = image bytes, ?name=file.png)."""
import http.server, urllib.parse, pathlib, sys
OUT = pathlib.Path(sys.argv[1])
class H(http.server.BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "https://chatgpt.com")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "content-type")
        self.send_header("Access-Control-Allow-Private-Network", "true")
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_GET(self):
        page = b"""<!doctype html><meta charset=utf-8><title>recv</title><body>waiting<script>
window.addEventListener('message', async e => {
  const {name, blob} = e.data || {}; if (!blob) return;
  const r = await fetch('/?name=' + encodeURIComponent(name), {method: 'POST', body: blob});
  document.body.textContent += ' | ' + name + ' ' + (await r.text());
  e.source && e.source.postMessage({ack: name}, '*');
});
if (window.opener) window.opener.postMessage({ready: true}, '*');
</script>"""
        self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(page)
    def do_POST(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        data = self.rfile.read(int(self.headers["Content-Length"]))
        if "form-urlencoded" in (self.headers.get("Content-Type") or ""):
            import base64
            f = urllib.parse.parse_qs(data.decode("ascii"))
            q["name"] = f["name"]
            data = base64.b64decode(f["data"][0].split(",", 1)[-1])
        name = pathlib.Path(q["name"][0]).name
        (OUT / name).write_bytes(data)
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(f"ok {len(data)}".encode())
http.server.ThreadingHTTPServer(("127.0.0.1", 8765), H).serve_forever()

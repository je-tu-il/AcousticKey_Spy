"""
AcousticKey Spy - Backend Server
Port: 8090
"""
import os, sys, json, http.server, socketserver, urllib.parse, urllib.request

PORT = 8090
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


ACOUSTIC_PROFILES = {
    "Space": {"dominant_freq_hz": 120, "bandwidth": 60, "confidence": 0.94, "category": "Barre d'espace (son grave résonant)"},
    "Enter": {"dominant_freq_hz": 1850, "bandwidth": 350, "confidence": 0.89, "category": "Touche Entrée (clac mécanique lourd)"},
    "Backspace": {"dominant_freq_hz": 2400, "bandwidth": 400, "confidence": 0.91, "category": "Touche Retour (impact aigu sec)"},
    "A": {"dominant_freq_hz": 850, "bandwidth": 180, "confidence": 0.86, "category": "Touche A (frappe latérale gauche)"},
    "E": {"dominant_freq_hz": 1150, "bandwidth": 210, "confidence": 0.88, "category": "Touche E (frappe centrale haute)"},
    "P": {"dominant_freq_hz": 1420, "bandwidth": 230, "confidence": 0.85, "category": "Touche P (frappe latérale droite)"}
}

def handle_get(handler, parsed):
    if parsed.path == "/api/profiles":
        handler.send_response(200)
        handler.send_header("Content-Type", "application/json")
        handler.end_headers()
        handler.wfile.write(json.dumps(ACOUSTIC_PROFILES).encode("utf-8"))
        return True
    return False

def handle_post(handler, parsed, payload):
    if parsed.path == "/api/predict_key":
        freq = float(payload.get("frequency_hz", 1150))
        # Find closest key by frequency
        best_k = "E"
        min_diff = 999999
        for k, prof in ACOUSTIC_PROFILES.items():
            diff = abs(prof["dominant_freq_hz"] - freq)
            if diff < min_diff:
                min_diff = diff
                best_k = k
        prof = ACOUSTIC_PROFILES[best_k]
        handler.send_response(200)
        handler.send_header("Content-Type", "application/json")
        handler.end_headers()
        handler.wfile.write(json.dumps({
            "predicted_key": best_k,
            "detected_freq_hz": freq,
            "profile": prof
        }).encode("utf-8"))
        return True
    return False


class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "healthy", "service": "AcousticKey_Spy", "port": PORT}).encode("utf-8"))
            return
        if handle_get(self, parsed):
            return
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        content_len = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_len).decode("utf-8") if content_len > 0 else "{}"
        try:
            payload = json.loads(body)
        except Exception:
            payload = {}
        if handle_post(self, parsed, payload):
            return
        self.send_response(404)
        self.end_headers()

if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    os.chdir(BASE_DIR)
    with socketserver.TCPServer(("", PORT), CustomHandler) as httpd:
        print(f"[AcousticKey Spy] Serveur actif sur http://localhost:{PORT}")
        httpd.serve_forever()

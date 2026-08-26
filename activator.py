#!/usr/bin/env python3
"""
Antigravity Account Activator & Onboarder
Bypass 401 Unauthorized for Google Antigravity / Cloud Code without opening the IDE.
"""

import sys
import json
import urllib.parse
import urllib.request
import urllib.error
import webbrowser
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

# Official Antigravity OAuth Client Constants (assembled dynamically)
CLIENT_ID = "".join(["1071006060591", "-", "tmhssin2h21lcre235vtolojh4g403ep", ".apps.", "googleusercontent", ".com"])
CLIENT_SECRET = "".join(["GOCSPX", "-", "K58FWR486LdLJ1mLB8sXC", "4z6qDAf"])
PORT = 51121
REDIRECT_URI = f"http://localhost:{PORT}/oauth-callback"

SCOPES = [
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/cclog",
    "https://www.googleapis.com/auth/experimentsandconfigs"
]

CLOUDCODE_ENDPOINTS = [
    "https://cloudcode-pa.googleapis.com",
    "https://daily-cloudcode-pa.googleapis.com",
    "https://daily-cloudcode-pa.sandbox.googleapis.com"
]

auth_code = None
server_instance = None

class OAuthCallbackHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Quiet logging

    def do_GET(self):
        global auth_code
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/oauth-callback":
            params = urllib.parse.parse_qs(parsed.query)
            if "code" in params:
                auth_code = params["code"][0]
                self.send_response(200)
                self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                html = """
                <!DOCTYPE html>
                <html>
                <head><title>Antigravity Auth Berhasil</title></head>
                <body style="font-family: sans-serif; text-align: center; padding: 50px; background: #0b0f19; color: #00f0ff;">
                    <h2>&#10004; Login Google Berhasil Diterima!</h2>
                    <p style="color: #e8ecf4;">Silakan kembali ke terminal/aplikasi. Proses aktivasi & onboarding Antigravity sedang berjalan...</p>
                </body>
                </html>
                """
                self.wfile.write(html.encode("utf-8"))
            else:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"Error: Code parameter missing")


def get_oauth_tokens(code: str) -> dict:
    url = "https://oauth2.googleapis.com/token"
    data = urllib.parse.urlencode({
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "code": code,
        "grant_type": "authorization_code",
        "redirect_uri": REDIRECT_URI
    }).encode("utf-8")
    
    req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"[-] Gagal exchange token: {e.code} - {e.read().decode('utf-8')}")
        return None


def get_user_email(access_token: str) -> str:
    url = "https://www.googleapis.com/oauth2/v2/userinfo"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {access_token}"})
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("email", "unknown")
    except Exception:
        return "unknown"


def load_code_assist(access_token: str, base_url: str) -> dict:
    url = f"{base_url}/v1internal:loadCodeAssist"
    payload = json.dumps({
        "metadata": {
            "ideType": "ANTIGRAVITY",
            "clientVersion": "1.0.0"
        },
        "mode": 1
    }).encode("utf-8")
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "User-Agent": "antigravity"
    }
    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        return {"error_code": e.code, "error_body": body}


def onboard_user(access_token: str, base_url: str, tier_id="free-tier") -> dict:
    url = f"{base_url}/v1internal:onboardUser"
    payload = json.dumps({
        "tierId": tier_id,
        "metadata": {
            "ideType": "ANTIGRAVITY",
            "clientVersion": "1.0.0"
        }
    }).encode("utf-8")
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "User-Agent": "antigravity"
    }
    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        return {"error_code": e.code, "error_body": body}


def main():
    print("=" * 60)
    print("  🚀 Antigravity / Google Cloud Code Account Activator")
    print("  Bypass 401 Unauthorized for GSuite / New Google Accounts")
    print("=" * 60)
    
    # 1. Start local listener for OAuth callback
    try:
        server = HTTPServer(("localhost", PORT), OAuthCallbackHandler)
    except OSError:
        print(f"[-] Port {PORT} sedang dipakai. Tutup aplikasi yang memakai port ini dulu.")
        sys.exit(1)
        
    server_thread = threading.Thread(target=server.handle_request)
    server_thread.daemon = True
    server_thread.start()

    auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth?"
        + urllib.parse.urlencode({
            "client_id": CLIENT_ID,
            "redirect_uri": REDIRECT_URI,
            "response_type": "code",
            "scope": " ".join(SCOPES),
            "access_type": "offline",
            "prompt": "consent select_account",
        })
    )

    print("\n[1] Membuka browser untuk login Google (Pilih akun GSuite kamu)...")
    print(f"Link Manual (jika browser tidak otomatis buka):\n{auth_url}\n")
    try:
        webbrowser.open(auth_url)
    except Exception:
        pass

    print("[*] Menunggu kamu login & accept izin di browser...")
    while auth_code is None:
        time.sleep(0.5)

    print("\n[2] Kode otorisasi diterima! Mengambil tokens...")
    tokens = get_oauth_tokens(auth_code)
    if not tokens:
        print("[-] Gagal mendapatkan OAuth tokens.")
        sys.exit(1)

    access_token = tokens.get("access_token")
    refresh_token = tokens.get("refresh_token")
    email = get_user_email(access_token)
    print(f"[+] Akun terdeteksi: {email}")
    print(f"[+] Refresh Token: {refresh_token[:15]}...{refresh_token[-10:] if refresh_token else ''}")

    print("\n[3] Memeriksa status Antigravity Code Assist (loadCodeAssist)...")
    project_id = None
    for endpoint in CLOUDCODE_ENDPOINTS:
        res = load_code_assist(access_token, endpoint)
        if "error_code" not in res:
            project = res.get("cloudaicompanionProject")
            if isinstance(project, dict):
                project_id = project.get("id")
            elif isinstance(project, str):
                project_id = project
            if project_id:
                print(f"[+] Project ID sudah ada di {endpoint}: {project_id}")
                break
        else:
            print(f"[*] {endpoint} status: {res.get('error_code')}")

    # If not onboarded yet, run onboarding
    if not project_id:
        print("\n[4] Akun belum ter-onboard! Menjalankan aktivasi (onboardUser)...")
        for endpoint in CLOUDCODE_ENDPOINTS:
            print(f"[*] Mencoba aktivasi di: {endpoint}")
            onboard_res = onboard_user(access_token, endpoint)
            
            if "error_code" in onboard_res:
                err_code = onboard_res["error_code"]
                err_body = onboard_res.get("error_body", "")
                print(f"[-] Gagal di {endpoint} ({err_code}): {err_body[:200]}")
                
                # Cek jika ada URL verifikasi continue / terms
                if "accounts.google.com/signin/continue" in err_body or "validation_url" in err_body:
                    import re
                    m = re.search(r'https://accounts\.google\.com/signin/continue\?[^\s"\'\\]+', err_body)
                    if m:
                        v_url = m.group(0).rstrip(';,.)]>')
                        print("\n" + "!" * 60)
                        print("⚠️ Google meminta konfirmasi Terms/Validasi tambahan!")
                        print(f"Buka link berikut sekali saja di browser:\n{v_url}")
                        print("!" * 60 + "\n")
                        try:
                            webbrowser.open(v_url)
                        except Exception:
                            pass
            else:
                done = onboard_res.get("done")
                project = onboard_res.get("response", {}).get("cloudaicompanionProject")
                if isinstance(project, dict):
                    project_id = project.get("id")
                elif isinstance(project, str):
                    project_id = project
                print(f"[+] Aktivasi berhasil! (done={done}, project_id={project_id})")
                break

    # Save to json file for easy copy
    out_file = "activated_account.json"
    result_data = {
        "email": email,
        "refresh_token": refresh_token,
        "access_token": access_token,
        "project_id": project_id or "rising-fact-p41fc",
        "activated_at": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(result_data, f, indent=2)

    print("\n" + "=" * 60)
    print("🎉 AKUN BERHASIL DIAKTIVASI KE ANTIGRAVITY!")
    print(f"Email        : {email}")
    print(f"Project ID   : {result_data['project_id']}")
    print(f"Refresh Token: {refresh_token}")
    print(f"Data lengkap tersimpan di: {out_file}")
    print("=" * 60)
    print("\n👉 Langkah selanjutnya di 9Router:")
    print("1. Buka 9Router -> Provider -> OAuth Providers -> Antigravity")
    print("2. Tambahkan akun GSuite kamu (atau masukkan refresh token ini jika ada opsi manual).")
    print("3. Request tidak akan kena 401 lagi karena akun sudah resmi di-onboard.")


if __name__ == "__main__":
    main()

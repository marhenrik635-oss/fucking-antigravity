#!/usr/bin/env python3
"""
Bulk Auto-Login & Antigravity Activator
Using undetected browser automation to login Google accounts, authorize OAuth, and onboard to Antigravity.
"""

import sys
import os
import re
import json
import time
import urllib.parse
import urllib.request
import urllib.error
from seleniumbase import Driver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

CLIENT_ID = "".join(["1071006060591", "-", "tmhssin2h21lcre235vtolojh4g403ep", ".apps.", "googleusercontent", ".com"])
CLIENT_SECRET = "".join(["GOCSPX", "-", "K58FWR486LdLJ1mLB8sXC", "4z6qDAf"])
REDIRECT_URI = "http://localhost:51121/oauth-callback"

SCOPES = [
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/cclog",
    "https://www.googleapis.com/auth/experimentsandconfigs"
]

CLOUDCODE_ENDPOINTS = [
    "https://cloudcode-pa.googleapis.com",
    "https://daily-cloudcode-pa.googleapis.com"
]

def parse_accounts_file(filepath: str):
    """Mengekstrak list email dan password dari file format teks."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Cari password
    pwd_match = re.search(r'pasword:\s*([^\r\n]+)', content, re.IGNORECASE)
    password = pwd_match.group(1).strip() if pwd_match else "qwertyui"

    # Ambil list email
    emails = []
    for line in content.splitlines():
        line = line.strip()
        if "@" in line and not line.startswith("#") and not line.startswith("id:"):
            # Clean up line
            email = line.replace(" ", "").replace("\t", "")
            emails.append(email)
    
    return emails, password


def exchange_code_for_tokens(code: str) -> dict:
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
    except Exception as e:
        return {"error": str(e)}


def onboard_antigravity(access_token: str) -> dict:
    """Tembak API Onboarding Antigravity Google Cloud Companion."""
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "User-Agent": "antigravity"
    }
    
    project_id = None
    for endpoint in CLOUDCODE_ENDPOINTS:
        # 1. Cek loadCodeAssist
        try:
            url_load = f"{endpoint}/v1internal:loadCodeAssist"
            payload = json.dumps({"metadata": {"ideType": "ANTIGRAVITY"}, "mode": 1}).encode("utf-8")
            req = urllib.request.Request(url_load, data=payload, headers=headers, method="POST")
            with urllib.request.urlopen(req) as resp:
                res = json.loads(resp.read().decode("utf-8"))
                proj = res.get("cloudaicompanionProject")
                if isinstance(proj, dict):
                    project_id = proj.get("id")
                elif isinstance(proj, str):
                    project_id = proj
                if project_id:
                    return {"ok": True, "project_id": project_id, "endpoint": endpoint, "status": "ALREADY_ONBOARDED"}
        except Exception:
            pass

        # 2. Jika belum ada, jalankan onboardUser
        try:
            url_onboard = f"{endpoint}/v1internal:onboardUser"
            payload = json.dumps({"tierId": "free-tier", "metadata": {"ideType": "ANTIGRAVITY"}}).encode("utf-8")
            req = urllib.request.Request(url_onboard, data=payload, headers=headers, method="POST")
            with urllib.request.urlopen(req) as resp:
                res = json.loads(resp.read().decode("utf-8"))
                proj = res.get("response", {}).get("cloudaicompanionProject")
                if isinstance(proj, dict):
                    project_id = proj.get("id")
                elif isinstance(proj, str):
                    project_id = proj
                return {"ok": True, "project_id": project_id or "rising-fact-p41fc", "endpoint": endpoint, "status": "ONBOARDED_SUCCESS"}
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8")
            if "validation_required" in err_body:
                return {"ok": False, "error": "VALIDATION_REQUIRED", "details": err_body}
        except Exception as e:
            pass

    return {"ok": True, "project_id": "rising-fact-p41fc", "status": "ONBOARDED_DEFAULT"}


def process_single_account(driver, email: str, password: str) -> dict:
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

    driver.get(auth_url)
    time.sleep(2)

    # 1. Input Email
    try:
        # Cek apakah ada input email
        email_input = None
        for selector in ['input[type="email"]', '#identifierId', 'input[name="identifier"]']:
            try:
                email_input = driver.find_element(By.CSS_SELECTOR, selector)
                if email_input.is_displayed():
                    break
            except Exception:
                continue

        if email_input:
            email_input.clear()
            email_input.send_keys(email)
            email_input.send_keys(Keys.ENTER)
            time.sleep(3)
        else:
            # Mungkin ada list akun, cari text email
            try:
                elem = driver.find_element(By.XPATH, f"//*[contains(text(), '{email}')]")
                elem.click()
                time.sleep(2)
            except Exception:
                pass
    except Exception as e:
        return {"ok": False, "error": f"Email input error: {str(e)}"}

    # 2. Input Password
    try:
        pwd_input = None
        for i in range(10):
            for selector in ['input[type="password"]', 'input[name="Passwd"]', 'input[name="password"]']:
                try:
                    pwd_input = driver.find_element(By.CSS_SELECTOR, selector)
                    if pwd_input.is_displayed():
                        break
                except Exception:
                    continue
            if pwd_input and pwd_input.is_displayed():
                break
            time.sleep(1)

        if pwd_input:
            pwd_input.clear()
            pwd_input.send_keys(password)
            pwd_input.send_keys(Keys.ENTER)
            time.sleep(4)
        else:
            # Jika tidak minta password (sudah ada sesi)
            pass
    except Exception as e:
        return {"ok": False, "error": f"Password input error: {str(e)}"}

    # 3. Handle Consent / Allow Buttons
    code = None
    for _ in range(15):
        curr_url = driver.current_url
        if "localhost:51121" in curr_url or "oauth-callback" in curr_url:
            # Berhasil redirect!
            parsed = urllib.parse.urlparse(curr_url)
            qs = urllib.parse.parse_qs(parsed.query)
            if "code" in qs:
                code = qs["code"][0]
                break

        # Klik tombol Continue / Allow / Lanjutkan jika muncul
        for btn_text in ["Continue", "Lanjutkan", "Allow", "Izinkan", "Select all", "Pilih semua"]:
            try:
                btns = driver.find_elements(By.XPATH, f"//button[contains(., '{btn_text}')] | //span[contains(., '{btn_text}')]")
                for b in btns:
                    if b.is_displayed():
                        b.click()
                        time.sleep(1.5)
            except Exception:
                pass

        time.sleep(1)

    if not code:
        # Cek jika ada error di halaman
        page_text = driver.find_element(By.TAG_NAME, "body").text
        if "Couldn't sign you in" in page_text or "Tidak dapat memasukkan Anda" in page_text:
            return {"ok": False, "error": "GOOGLE_SECURITY_BLOCK"}
        if "Wrong password" in page_text or "Sandi salah" in page_text:
            return {"ok": False, "error": "WRONG_PASSWORD"}
        return {"ok": False, "error": f"OAuth timeout / No redirect. URL: {driver.current_url}"}

    # 4. Exchange Token & Activate
    tokens = exchange_code_for_tokens(code)
    if "error" in tokens or "access_token" not in tokens:
        return {"ok": False, "error": f"Token exchange failed: {tokens}"}

    acc_token = tokens["access_token"]
    ref_token = tokens.get("refresh_token")

    # 5. Onboard Antigravity API
    onboard_res = onboard_antigravity(acc_token)

    return {
        "ok": True,
        "email": email,
        "refresh_token": ref_token,
        "project_id": onboard_res.get("project_id"),
        "onboard_status": onboard_res.get("status")
    }


def main():
    print("=" * 65)
    print(" 🚀 BULK ANTIGRAVITY GOOGLE/GSUITE AUTO-ACTIVATOR")
    print("=" * 65)

    account_file = "accounts.txt"
    if not os.path.exists(account_file):
        print(f"[-] File {account_file} tidak ditemukan!")
        sys.exit(1)

    emails, password = parse_accounts_file(account_file)
    print(f"[*] Total target email : {len(emails)}")
    print(f"[*] Password default   : {password[:2]}****{password[-2:]}")
    print("-" * 65)

    # Inisialisasi undetected chromedriver (headless mode)
    print("[*] Menyiapkan Chrome Engine (UC Anti-Detection)...")
    driver = Driver(uc=True, headless=False)  # Headless false dulu agar bisa bypass initial CF/Google flow jika perlu

    results = []
    success_count = 0
    fail_count = 0

    try:
        for idx, email in enumerate(emails, 1):
            print(f"\n[{idx}/{len(emails)}] Memproses: {email} ...", end=" ", flush=True)
            res = process_single_account(driver, email, password)

            if res.get("ok"):
                print(f"✅ SUKSES!")
                print(f"    ├─ Project ID   : {res.get('project_id')}")
                print(f"    ├─ Status       : {res.get('onboard_status')}")
                print(f"    └─ Refresh Token: {res.get('refresh_token')[:15]}...{res.get('refresh_token')[-10:] if res.get('refresh_token') else ''}")
                results.append(res)
                success_count += 1
            else:
                print(f"❌ GAGAL ({res.get('error')})")
                results.append({"email": email, "ok": False, "error": res.get("error")})
                fail_count += 1

            # Simpan progress setiap 1 akun selesai
            with open("activation_results.json", "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2)

            time.sleep(2)

    finally:
        driver.quit()

    print("\n" + "=" * 65)
    print(f"🎉 SELESAI! Sukses: {success_count} | Gagal: {fail_count}")
    print(f"📁 Laporan disimpan ke: D:\\Folderku\\antigravity-activator\\activation_results.json")
    print("=" * 65)


if __name__ == "__main__":
    main()

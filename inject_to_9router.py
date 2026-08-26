#!/usr/bin/env python3
"""
Antigravity Accounts Injector for 9Router
Safely injects activated Google Antigravity accounts directly into 9Router SQLite DB.
"""

import os
import sys
import json
import uuid
import shutil
import sqlite3
import datetime

DB_PATH = os.path.expandvars(r"%APPDATA%\9router\db\data.sqlite")
ACTIVATION_FILE = r"D:\Folderku\antigravity-activator\activation_results.json"

SCOPE = "https://www.googleapis.com/auth/cloud-platform https://www.googleapis.com/auth/cclog https://www.googleapis.com/auth/userinfo.profile openid https://www.googleapis.com/auth/experimentsandconfigs https://www.googleapis.com/auth/userinfo.email"

def main():
    print("=" * 65)
    print(" 🔌 ANTIGRAVITY ACCOUNTS INJECTOR FOR 9ROUTER")
    print("=" * 65)

    if not os.path.exists(DB_PATH):
        print(f"[-] Database 9Router tidak ditemukan di: {DB_PATH}")
        sys.exit(1)

    if not os.path.exists(ACTIVATION_FILE):
        print(f"[-] File aktivasi tidak ditemukan di: {ACTIVATION_FILE}")
        sys.exit(1)

    # 1. Backup DB
    backup_path = DB_PATH + f".bak_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(DB_PATH, backup_path)
    print(f"[+] Backup database tersimpan di: {backup_path}")

    # 2. Load Activated Accounts
    with open(ACTIVATION_FILE, "r", encoding="utf-8") as f:
        activated_list = json.load(f)

    valid_accounts = [acc for acc in activated_list if acc.get("ok") and acc.get("refresh_token")]
    print(f"[*] Total akun valid siap di-inject: {len(valid_accounts)}")

    # 3. Connect DB & Read existing emails
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT email FROM providerConnections WHERE provider='antigravity';")
    existing_emails = set(row[0].lower() for row in cursor.fetchall() if row[0])
    print(f"[*] Akun Antigravity yang sudah ada di 9Router: {len(existing_emails)}")

    now_iso = datetime.datetime.utcnow().isoformat() + "Z"
    expires_iso = (datetime.datetime.utcnow() + datetime.timedelta(hours=1)).isoformat() + "Z"

    injected_count = 0
    skipped_count = 0

    for acc in valid_accounts:
        email = acc["email"].strip()
        if email.lower() in existing_emails:
            print(f"    - [SKIP] {email} (sudah ada)")
            skipped_count += 1
            continue

        conn_id = str(uuid.uuid4())
        project_id = acc.get("project_id") or "aicode-consumers"
        refresh_token = acc["refresh_token"]
        access_token = acc.get("access_token") or ""

        data_payload = {
            "accessToken": access_token,
            "refreshToken": refresh_token,
            "expiresAt": expires_iso,
            "scope": SCOPE,
            "projectId": project_id,
            "testStatus": "active",
            "expiresIn": 3599,
            "lastRefreshAt": now_iso,
            "errorCode": None,
            "backoffLevel": 0,
            "lastUsedAt": None,
            "consecutiveUseCount": 0,
            "lastError": None,
            "lastErrorAt": None
        }

        data_json = json.dumps(data_payload)

        cursor.execute(
            """
            INSERT INTO providerConnections (
                id, provider, authType, name, email, priority, isActive, data, createdAt, updatedAt
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                conn_id,
                "antigravity",
                "oauth",
                email,
                email,
                1,
                1,
                data_json,
                now_iso,
                now_iso
            )
        )
        print(f"    + [INJECT] {email} -> Project: {project_id}")
        injected_count += 1

    conn.commit()

    # 4. Verify Total Accounts in 9Router
    cursor.execute("SELECT COUNT(*) FROM providerConnections WHERE provider='antigravity';")
    total_antigravity = cursor.fetchone()[0]

    conn.close()

    print("\n" + "=" * 65)
    print(f"🎉 SELESAI!")
    print(f"  ├─ Berhasil di-inject : {injected_count} akun")
    print(f"  ├─ Dilewati (duplikat): {skipped_count} akun")
    print(f"  └─ Total akun Antigravity aktif di 9Router: {total_antigravity} akun")
    print("=" * 65)
    print("\n👉 Akun sudah aktif di 9Router! Kuota multi-account pool siap digunakan.")

if __name__ == "__main__":
    main()

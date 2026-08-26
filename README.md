<div align="center">

# 🚀 Fucking Antigravity

**Automated Headless Onboarding, Multi-Account OAuth Activator & 9Router Injector for Google Antigravity (Cloud Code)**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg?style=flat-square)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Headless-green.svg?style=flat-square)](https://playwright.dev/)
[![9Router](https://img.shields.io/badge/9Router-Compatible-purple.svg?style=flat-square)](https://github.com/decolua/9router)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

*Bypass Google Workspace 401 Unauthorized & missing Project ID without ever opening the Antigravity IDE.*

---

</div>

## 📌 Latar Belakang Masalah (The 401 Dilemma)

Saat menghubungkan akun Google Workspace / GSuite baru ke AI Router seperti [9Router](https://github.com/decolua/9router) atau proxy Antigravity, request API sering gagal dengan error:
- `401 Unauthorized`
- `422 Missing Google projectId for Antigravity account`

### Mengapa ini terjadi?
Akun Google yang belum pernah membuka Antigravity IDE **belum memiliki Google Cloud Companion Project** (`cloudaicompanionProject`). Selain itu, akun baru sering terganjal dua pos pemeriksaan:
1. **Workspace Terms of Service** dialog (`Welcome to your new account` ➔ butuh klik `I understand`).
2. **Security Consent Prompt** (`Make sure you downloaded this app from Google` ➔ butuh klik `Sign in`).

**Fucking Antigravity** mengotomatisasi 100% proses pos pemeriksaan ini di background secara headless, menembak API aktivasi `onboardUser` ke backend Google Cloud, dan langsung meng-inject akun-akun tersebut ke database 9Router.

---

## ⚡ Fitur Utama

- 🤖 **100% Headless Auto-Login:** Berjalan murni di memori tanpa membuka jendela Chrome / popup di layar menggunakan Playwright Stealth.
- 🛡️ **Auto-Bypass Checkpoints:** Menangani Workspace ToS (`I understand`) dan Security Dialog (`Sign in / Continue / Allow`) secara otomatis.
- 🚀 **Auto-Onboard Cloud Companion API:** Menembak endpoint internal `cloudcode-pa.googleapis.com/v1internal:onboardUser` untuk mem-provisioning Google Project ID resmi.
- 📦 **Bulk Multi-Account Processor:** Mampu memproses puluhan akun sekaligus dari file list `accounts.txt`.
- 🔌 **Direct 9Router DB Injector:** Otomatis memasukkan seluruh akun yang berhasil diaktifkan ke SQLite database 9Router (`providerConnections`) lengkap dengan auto-backup database.
- 👤 **Single Interactive Mode:** Tersedia mode manual/interaktif lewat browser biasa untuk 1 akun.

---

## 🏗️ Cara Kerja & Arsitektur

```
 [ accounts.txt ] 
        │
        ▼ (Bulk Headless Engine)
 ┌────────────────────────────────────────────────────────┐
 │ 1. Playwright Stealth loads Antigravity OAuth URL      │
 │ 2. Auto-fills Email & Password                         │
 │ 3. Auto-accepts Workspace Terms & Security Consent     │
 │ 4. Captures OAuth redirect code at callback listener   │
 └──────────────────────────┬─────────────────────────────┘
                            ▼
 ┌────────────────────────────────────────────────────────┐
 │ 5. Exchange code -> access_token & refresh_token       │
 │ 6. POST /v1internal:onboardUser to Google Cloud Code   │
 │ 7. Companion Project ID Generated                      │
 └──────────────────────────┬─────────────────────────────┘
                            ▼
 [ activation_results.json & refresh_tokens.txt ]
                            │
                            ▼ (inject_to_9router.py)
 [ 9Router SQLite DB ] ➔ Multi-Account Antigravity Pool (HTTP 200 Ready!)
```

---

## 📦 Instalasi & Persyaratan

Pastikan sudah terinstall **Python 3.9+**.

```bash
# 1. Clone repository
git clone https://github.com/marhenrik635-oss/fucking-antigravity.git
cd fucking-antigravity

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install browser engine Playwright
playwright install chromium
```

---

## 🚀 Penggunaan

### Mode 1: Bulk Headless Auto-Activator (Rekomendasi untuk Banyak Akun)

1. Siapkan file `accounts.txt` (bisa mengcopy dari `accounts.example.txt`):
   ```text
   pasword: your_password_here
   ==================
   user1@yourdomain.com
   user2@yourdomain.com
   user3@yourdomain.com
   ```
2. Jalankan script:
   ```bash
   python auto_headless.py
   # Atau dobel klik run_headless.bat (Windows)
   ```
3. Script akan memproses seluruh akun satu per satu di background dan menampilkan status log:
   ```text
   [01/30] user1@yourdomain.com ... ✅ SUKSES!
          ├─ Status       : ONBOARDED_SUCCESS
          ├─ Project ID   : seismic-advice-3dx1j
          └─ Refresh Token: 1//0gVK-JG4Rw...
   ```
4. Hasil akan otomatis tersimpan di `activation_results.json` dan `refresh_tokens.txt`.

---

### Mode 2: Auto-Inject ke 9Router

Setelah menjalankan Mode 1 dan akun berhasil diaktifkan:

```bash
python inject_to_9router.py
# Atau dobel klik run_inject_9router.bat (Windows)
```

Script akan:
- Membuat backup database 9Router (`data.sqlite.bak_timestamp`).
- Membaca `activation_results.json`.
- Melewati akun yang sudah ada (mencegah duplikat).
- Meng-insert seluruh akun baru ke tabel `providerConnections`.
- Akun Antigravity kamu di 9Router langsung bertambah dan siap dipakai load-balancing!

---

### Mode 3: Single Account Interactive Mode

Jika hanya ingin mengaktifkan 1 akun secara manual melalui browser GUI biasa:

```bash
python activator.py
# Atau dobel klik run.bat (Windows)
```

Browser akan terbuka otomatis ➔ login Google ➔ token dan Project ID akan dicetak di terminal.

---

## 📁 Struktur File

```
fucking-antigravity/
├── activator.py            # Single account interactive browser activator
├── auto_headless.py        # 100% Headless bulk activator via Playwright
├── inject_to_9router.py    # Auto-inject akun ke 9Router SQLite DB
├── accounts.example.txt    # Contoh template input list akun
├── requirements.txt        # Python package dependencies
├── run.bat                 # Windows runner untuk single activator
├── run_headless.bat        # Windows runner untuk bulk headless activator
├── run_inject_9router.bat  # Windows runner untuk 9Router injector
└── README.md               # Dokumentasi
```

---

## ⚖️ Disclaimer & License

Tool ini dibuat untuk tujuan edukasi, riset otomasi, dan manajemen akun developer pribadi. Gunakan dengan bijak sesuai dengan ketentuan layanan masing-masing platform.

Didistribusikan di bawah lisensi **MIT License**.

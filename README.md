# ⏰ Backtest 2025 — Time Machine

> **"Pilih tanggal → lihat prediksi → fast-forward → cek hasil."**

Aplikasi backtest interaktif untuk memvalidasi **IDX Screener Scoring Engine**. Mundur ke tanggal mana pun di tahun 2025, lihat rekomendasi BUY saat itu lengkap dengan proyeksi TP/SL, lalu "fast-forward" untuk melihat hasil aktualnya.

![Status](https://img.shields.io/badge/status-production-brightgreen)
![Python](https://img.shields.io/badge/python-3.11-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## ✨ Fitur

### 📅 Time Machine
- **118 tanggal backtest** sepanjang Januari–Desember 2025
- Pilih tanggal → klik **Screen BUY** → lihat semua sinyal BUY saat itu
- Klik **Cek Hasil Aktual** → lihat return riil + TP mana yang kena ✅/❌

### 🎯 Proyeksi TP (ATR-Based Conservative)
- **TP1, TP2, TP3** berbasis kelipatan ATR (1x, 1.8x, 2.5x)
- **Estimasi hari** ke tiap level target
- **Stop Loss** 1.5x ATR di bawah harga
- **Range Entry Rekomendasi** — harga ideal untuk masuk

### 📊 Forward Return Lookup
- Pilih range: **5 / 10 / 15 / 20 / 30 hari**
- Lihat **harga aktual + tanggal akhir** range
- Cek **TP mana yang tercapai** (TP1/TP2/TP3 hit)

### 🏷 Gaya Trading
- Klasifikasi otomatis: Intraday / Swing / Position
- Berdasarkan ATR% (Average True Range)

---

## 🚀 Cara Pakai

### 1. Clone & install
```bash
git clone https://github.com/Attaboy473/backtest-2025-time-machine.git
cd backtest-2025-time-machine
pip install yfinance ta fastapi uvicorn
```

### 2. Jalankan
```bash
python main.py
```

### 3. Buka browser
```
http://localhost:8001
```

> 💡 Double-klik `RUN_BACKTEST.bat` untuk auto-start + auto-buka browser.

---

## 🧪 Contoh Penggunaan

### Skenario: "Apa yang terjadi kalau kita beli saham BUY tanggal 20 November 2025?"

1. Pilih tanggal **2025-11-20** dari dropdown
2. Pilih range **5 Hari**
3. Klik **🔍 Screen BUY**
4. Muncul 4 saham dengan sinyal BUY:
   - **TLKM** — Score 170, Range Entry Rp3,006–Rp3,199, TP1 Rp3,462 (+2.9%)
   - **UNVR** — Score 165, Range Entry Rp2,027–Rp2,319, TP1 Rp2,442 (+4.3%)
   - **ISAT** — Score 165, Range Entry Rp1,812–Rp1,923, TP1 Rp2,119 (+3.9%)
   - **BMRI** — Score 153, Range Entry Rp4,043–Rp4,253, TP1 Rp4,537 (+2.0%)
5. Klik **⏩ Cek Hasil Aktual**
6. Muncul hasil nyata per 27 November 2025:
   - **TLKM:** Rp3,301 (-1.9%) — TP1 ✅
   - **UNVR:** Rp2,342 (+0.0%) — TP1 ✅
   - **ISAT:** Rp2,192 (+7.5%) — TP1 ✅ TP2 ✅ TP3 ✅ 🔥
   - **BMRI:** Rp4,376 (-1.6%) — TP1 ✅

---

## 📊 Hasil Backtest 2025 (Ringkasan)

| Metrik | Hasil |
|--------|-------|
| **Observasi** | 2,184 data point |
| **TP1 Hit Rate** | **78.9%** |
| **TP2 Hit Rate** | **56.3%** |
| **TP3 Hit Rate** | **33.8%** |
| **Win Rate BUY** | **54.9%** |

> TP1 (target paling konservatif, 1x ATR) tercapai hampir **4 dari 5 kali**.

---

## 🧠 Scoring Engine (Identik dengan IDX Screener)

Backtest menggunakan **scoring engine yang 100% identik** dengan [IDX Screener](https://github.com/Attaboy473/idx-screener):

- 9 indikator teknikal (MA, RSI, MACD, Bollinger, ATR, Stochastic, ADX, EMA, Volume)
- 5 sinyal momentum (NR7, BB Squeeze, Volume Spike, Return, Higher High)
- Threshold rekomendasi yang sama (STRONG BUY ≥190, BUY ≥150, dst.)
- Likuiditas filter (downgrade otomatis untuk saham tidak likuid)

> **Bedanya:** Backtest mengecualikan fundamental (data historis PER/PBV/ROE tidak tersedia dari Yahoo Finance untuk backtesting).

---

## 🗂 Struktur File

```
backtest-2025-time-machine/
├── main.py              # Backend FastAPI + Scoring Engine + Forward Return Lookup
├── static/
│   └── index.html        # Time Machine UI
└── RUN_BACKTEST.bat      # One-click launcher
```

---

## 🔄 Perbandingan dengan IDX Screener

| Fitur | IDX Screener | Backtest 2025 |
|-------|:------------:|:-------------:|
| Real-time scoring | ✅ | ❌ (historis) |
| Fundamental scoring | ✅ | ❌ |
| Forward return lookup | ❌ | ✅ |
| TP Hit verification | ❌ | ✅ |
| Historical date picker | ❌ | ✅ |
| IHSG Dashboard | ✅ | ❌ |

---

## ⚠️ Disclaimer

Aplikasi ini adalah **alat backtest historis** untuk validasi teknis. Hasil backtest **TIDAK** menjamin performa di masa depan. Data berasal dari Yahoo Finance (delay ~15 menit). BUKAN rekomendasi investasi.

---

## 🛠 Tech Stack

- **Backend:** Python 3.11 + FastAPI + Uvicorn
- **Data:** Yahoo Finance (`yfinance`)
- **Indikator:** `ta` (Technical Analysis Library)
- **UI:** Vanilla HTML/CSS/JS

---

## 📝 Lisensi

MIT — bebas pakai, modifikasi, dan distribusi.

---

Dibuat dengan ❤️ oleh [Attaboy473](https://github.com/Attaboy473)

# 📚 Sistem Informasi Akademik

Aplikasi web untuk manajemen akademik universitas yang dibangun dengan Django dan FastAPI.

---

## 🚀 CARA MEMBUKA APLIKASI

### ⚡ Cara Tercepat (1 Menit)

Buka PowerShell di folder project dan jalankan:

```powershell
.\.venv\Scripts\Activate.ps1
.\run-dev.ps1
```

**Selesai!** Browser Anda akan otomatis membuka aplikasi.

---

## 📖 TUTORIAL LENGKAP

### **Langkah 1: Buka PowerShell**

1. Tekan `Windows + R`
2. Ketik: `powershell`
3. Tekan `Enter`
4. Navigasi ke folder project:
```powershell
cd d:\Akademik
```

### **Langkah 2: Aktifkan Virtual Environment**

Virtual environment adalah folder isolasi Python agar tidak bentrok dengan program lain.

```powershell
.\.venv\Scripts\Activate.ps1
```

Anda akan melihat `(.venv)` di depan prompt jika berhasil.

### **Langkah 3: Jalankan Aplikasi**

Gunakan script helper yang sudah disediakan:

```powershell
.\run-dev.ps1
```

**Apa yang akan terjadi:**
- ✅ Django web server akan start di `http://127.0.0.1:8000`
- ✅ FastAPI akan start di `http://127.0.0.1:8001`
- ✅ Browser akan terbuka otomatis ke halaman aplikasi
- ✅ API documentation akan terbuka di tab baru

### **Langkah 4: Akses Aplikasi**

| Aplikasi | URL | Keterangan |
|----------|-----|-----------|
| **Website Utama** | http://127.0.0.1:8000 | Aplikasi web akademik |
| **API Documentation** | http://127.0.0.1:8001/docs | Dokumentasi API interaktif |

---

## 🛑 CARA MENGHENTIKAN APLIKASI

Tekan `Ctrl + C` di PowerShell untuk menghentikan aplikasi.

---

## 💡 TROUBLESHOOTING

### **Masalah: Virtual environment tidak aktif**
**Solusi:** Pastikan Anda di folder `d:\Akademik` lalu jalankan:
```powershell
.\.venv\Scripts\Activate.ps1
```

### **Masalah: Port 8000 atau 8001 sudah terpakai**
**Solusi:** Tutup aplikasi lain yang menggunakan port tersebut, atau ubah port di `akademik/settings.py`

### **Masalah: Script tidak bisa dijalankan**
**Solusi:** Ubah execution policy:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

## 📊 FITUR APLIKASI

✅ **Manajemen Mahasiswa** - Data dan profil mahasiswa  
✅ **KRS (Kartu Rencana Studi)** - Registrasi mata kuliah  
✅ **Penilaian** - Input dan rekap nilai  
✅ **Absensi QR** - Sistem presensi berbasis QR code  
✅ **Tagihan & Pembayaran** - Billing otomatis dan tracking pembayaran  
✅ **Notifikasi** - Sistem notifikasi event akademik  
✅ **Transkrip** - Export transkrip akademik ke PDF  

---

## 📝 CATATAN TEKNIS

- **Framework:** Django 5.2.7
- **API:** FastAPI dengan Uvicorn
- **Database:** SQLite (default)
- **Virtual Environment:** Sudah tersedia di folder `.venv`
- **Port Django:** 8000
- **Port FastAPI:** 8001

Transcript PDF (Transkrip)
-------------------------

You can generate a printable PDF transcript using the included HTML template and WeasyPrint.

Quick usage (development):

- Install WeasyPrint: `pip install weasyprint`
- Generate PDF for a student by NIM or PK:

   `python manage.py generate_transcript <NIM_or_PK> --logo /path/to/logo.png --out /path/to/out.pdf`

The template is at `core/templates/core/transcript.html` and the CSS is in `core/static/core/transcript.css`.
If you don't have WeasyPrint installed, the command will raise an error explaining how to install it.

Billing service & scheduler
---------------------------

- Purpose: Automatically create billing/invoice records for all students at the start of every semester.
- Model: `core.models.Billing` (fields: `mahasiswa`, `semester`, `amount`, `due_date`, `status`).
- Generation logic: `core.services.billing.generate_billing_for_semester(semester, semester_start_date)` — creates one `Billing` per student if none exists yet.
- Amounts (by `prodi`): contains `'Teknik'` -> 5,000,000; contains `'Ekonomi'` -> 4,000,000; otherwise defaults to 4,000,000.
- Due date: 14 days after semester start.

Scheduler (APScheduler)
- The scheduler is started in `core.apps.CoreConfig.ready()` and will add yearly jobs for semester starts. Defaults to Jan 1 -> term 1 and Jul 1 -> term 2.
- Configure the schedule in `akademik/settings.py` by overriding `BILLING_SCHEDULE` (list of dicts with `month`, `day`, `term`).
- Note: APScheduler is an external dependency. Install it with:

```powershell
pip install apscheduler
```

Manual run

- You can create bills manually for a semester using the management command:

```powershell
python manage.py generate_billing --semester 2026/1 --start 2026-01-10
```
Payment webhook & processing
----------------------------

- The project includes a basic payment workflow:
  - `core.models.Payment` stores payment records.
  - `core.services.payment.process_payment(billing_id, amount, method)` processes a payment atomically and updates `Billing.status` (partial vs paid).
  - `core.services.payment.handle_webhook(payload)` verifies signature and calls `process_payment`.
  - Webhook endpoint: `POST /payments/webhook/` expects JSON body with `transaction_id`, `billing_id`, `amount`, `status`, `method`, and `signature`.

- Security: set `PAYMENT_WEBHOOK_SECRET` in `akademik/settings.py` to validate incoming webhooks. Signature is HMAC-SHA256 of canonical JSON payload.

Examples:
```powershell
# Example webhook payload (JSON)
{
  "transaction_id": "txn_123",
  "billing_id": 1,
  "amount": "5000000",
  "status": "success",
  "method": "gateway",
  "signature": "..."
}
```

- Install APScheduler and configure `PAYMENT_WEBHOOK_SECRET` before enabling production webhooks.

Attendance QR
-------------

- Utilities: `core.services.attendance.generate_attendance_qr(schedule_id, valid_minutes=15)` returns a `(PIL.Image, token)` tuple. Token is a JWT signed with `ATTENDANCE_SECRET` (defaults to `settings.SECRET_KEY`).
- Endpoint: GET `/attendance/qr/<schedule_id>/` (staff-only). Returns a PNG image of a QR code encoding the token.
- Dependencies: install `qrcode` and `PyJWT`:

```powershell
pip install qrcode[pil] PyJWT
```

- Example (Python):

```py
from core.services.attendance import generate_attendance_qr
img, token = generate_attendance_qr(123, valid_minutes=10)
img.save('qr.png')
```

---

## 📖 PANDUAN FITUR APLIKASI

### 📄 **Transkrip (Transkrip Akademik)**

Untuk menghasilkan transkrip PDF dari data akademik:

```powershell
# Install WeasyPrint terlebih dahulu
pip install weasyprint

# Generate transkrip untuk mahasiswa
python manage.py generate_transcript <NIM> --logo C:\path\to\logo.png --out C:\output\transkrip.pdf
```

**Contoh:**
```powershell
python manage.py generate_transcript 2024001 --out D:\Akademik\transkrips\2024001.pdf
```

Template transkrip ada di: `core/templates/core/transcript.html`  
CSS styling ada di: `core/static/core/transcript.css`

---

### 💰 **Sistem Tagihan (Billing)**

Aplikasi secara otomatis membuat tagihan untuk setiap mahasiswa di awal semester.

**Fitur:**
- 🔄 Tagihan otomatis per semester
- 💵 Jumlah berbeda per program studi (Teknik: 5jt, Ekonomi: 4jt)
- ⏰ Jatuh tempo 14 hari setelah awal semester
- 📊 Status tracking: Belum Bayar → Sebagian → Lunas

**Generate tagihan manual:**

```powershell
python manage.py generate_billing --semester 2026/1 --start 2026-01-10
```

**Penjadwalan otomatis:**
Ubah jadwal di `akademik/settings.py` dengan setting `BILLING_SCHEDULE`:
```python
BILLING_SCHEDULE = [
    {'month': 1, 'day': 1, 'term': 1},  # Ganjil: 1 Jan
    {'month': 7, 'day': 1, 'term': 2},  # Genap: 1 Jul
]
```

---

### 💳 **Sistem Pembayaran (Payment)**

Aplikasi menyediakan integrasi webhook untuk menerima notifikasi pembayaran dari gateway pembayaran.

**Cara kerja:**
1. Mahasiswa melakukan pembayaran melalui gateway
2. Gateway mengirim webhook ke aplikasi
3. Aplikasi memverifikasi tanda tangan dan update status
4. Tagihan diubah dari "Belum Bayar" → "Sebagian Lunas" → "Lunas"

**Konfigurasi:**
Set secret key di `akademik/settings.py`:
```python
PAYMENT_WEBHOOK_SECRET = "your-secret-key-here"
```

**Endpoint:** `POST /payments/webhook/`

**Contoh payload:**
```json
{
  "transaction_id": "txn_123",
  "billing_id": 1,
  "amount": "5000000",
  "status": "success",
  "method": "gateway",
  "signature": "hmac-sha256-signature"
}
```

---

### ✅ **Sistem Absensi QR (Attendance)**

Sistem presensi menggunakan QR code dengan validasi JWT untuk keamanan.

**Setup:**
```powershell
pip install qrcode[pil] PyJWT
```

**Generate QR Code (dari Python):**
```python
from core.services.attendance import generate_attendance_qr

# Generate QR untuk jadwal tertentu (valid 15 menit)
img, token = generate_attendance_qr(schedule_id=123, valid_minutes=15)
img.save('qr.png')
```

**Absensi QR:**
- 📱 Dosen scan QR code
- 👥 Mahasiswa scan QR dengan aplikasi mobile
- ✅ Sistem mencatat waktu scan
- 📌 Status:
  - **Hadir** = Scan dalam 15 menit dari jam mulai
  - **Terlambat** = Scan 15-30 menit dari jam mulai
  - **Ditolak** = Scan > 30 menit atau di luar jadwal

---

### 📊 **Laporan Absensi**

Analisis data absensi untuk keperluan monitoring:

```python
from core.services.attendance_reports import analyze_attendance_records

# Data absensi dalam format JSON
records = [
    {
        "nim": "2024001",
        "tanggal": "2026-01-21",
        "status": "HADIR",
        "hari": "Rabu",
        "jam": "08:00",
        "kelas": "Kalkulus I"
    },
    # ... data lainnya
]

# Analisis
report = analyze_attendance_records(records)

# Hasil berisi:
# - student_summary: persentase hadir per mahasiswa
# - warnings: mahasiswa dengan absensi < 75%
# - high_absence_slots: jam/hari dengan banyak absensi
# - recommendations: saran tindakan
```

---

### 📈 **Laporan Pembayaran**

Generate insight dari data pembayaran:

```python
from core.services.reports import generate_payment_insights_from_csv

# CSV format: nim,jumlah,tanggal,status
csv_text = """
2024001,5000000,2026-01-15,success
2024002,2500000,2026-01-18,success
2024003,,2026-02-15,pending
"""

# Analisis
report = generate_payment_insights_from_csv(csv_text)

# Hasil berisi:
# - total_revenue_month: total pendapatan bulan ini
# - collection_rate_percent: tingkat koleksi (%)
# - top_debtors: mahasiswa dengan tunggakan terbesar
# - reminders_count: jumlah yang perlu diingatkan
# - recommended_action: rekomendasi tindakan
```

---

## 🔧 SETUP LANJUTAN (Opsional)

### **Install dependency tambahan:**

```powershell
# Untuk scheduler billing
pip install apscheduler

# Untuk generate PDF transkrip
pip install weasyprint

# Untuk QR code absensi
pip install qrcode[pil] PyJWT
```

### **Cek kesehatan aplikasi:**

```powershell
python manage.py check
```

---

## 📚 STRUKTUR FOLDER

```
d:\Akademik\
├── akademik/          # Setting project Django
├── core/              # Aplikasi utama
│   ├── models.py      # Database models
│   ├── views.py       # Halaman web
│   ├── services/      # Business logic
│   ├── templates/     # Template HTML
│   └── static/        # CSS, JS, gambar
├── pmb/               # API FastAPI
├── manage.py          # Django commands
├── run-dev.ps1        # Script untuk start aplikasi
└── db.sqlite3         # Database
```

---

## ❓ FAQ

**Q: Port 8000/8001 sudah terpakai?**  
A: Ubah port di `akademik/settings.py` atau tutup aplikasi lain.

**Q: Bagaimana reset password admin?**  
A: Jalankan `python manage.py changepassword admin` di PowerShell.

**Q: Bagaimana backup database?**  
A: Copy file `db.sqlite3` ke tempat aman.

**Q: Ingin ubah dari SQLite ke PostgreSQL?**  
A: Ubah `DATABASES` di `akademik/settings.py` dan install `pip install psycopg2`.

---

## 📞 Butuh Bantuan?

Lihat dokumentasi lengkap di folder `diagrams/` untuk diagram sistem.

Enjoy menggunakan Sistem Informasi Akademik! 🎓

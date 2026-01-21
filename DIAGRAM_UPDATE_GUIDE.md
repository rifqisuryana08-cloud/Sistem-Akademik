# 🎯 PANDUAN LENGKAP UPDATE UML DIAGRAM - JANUARI 2026

## ✅ YANG TELAH DILAKUKAN

### 1. **Update Class Diagram** ✨
File: [`diagrams/class_diagram.mmd`](../diagrams/class_diagram.mmd)

**Modul yang ditambahkan/diupdate:**
- ✅ **Billing & Payment System** - Model untuk invoice dan payment tracking
- ✅ **Attendance System** - QR-based attendance dengan status (Hadir/Terlambat)
- ✅ **Notification System** - Event-driven notifications untuk berbagai event
- ✅ **Grade History** - Audit trail untuk perubahan nilai/grade
- ✅ **KRS Complete Flow** - Include full workflow dan validation chain
- ✅ **Semua relasi dan multiplicity** - Documented dengan jelas

### 2. **Dokumentasi Lengkap** 📚
File: [`diagrams/README.md`](../diagrams/README.md)

Berisi:
- Penjelasan setiap diagram
- Modul yang tercakup
- Update log dengan date
- Tools rekomendasi
- Checklist untuk update berikutnya

### 3. **Interactive HTML Viewer** 🌐
File: [`diagrams/index.html`](../diagrams/index.html)

Fitur:
- 📋 Overview lengkap sistem
- 🏗️ Class diagram dengan preview
- 👁️ Panduan viewing dengan 4 opsi
- 📦 Dokumentasi modul per modul
- 🔄 Update log dan changelog

### 4. **PowerShell Script untuk Viewing** ⚡
File: [`scripts/view-diagrams.ps1`](../scripts/view-diagrams.ps1)

Fitur:
- Interactive menu
- View diagrams langsung
- Export ke PNG/SVG
- Edit diagrams
- Open Mermaid Live Editor

---

## 🚀 CARA MELIHAT UPDATE

### **Opsi 1: HTML Viewer (PALING MUDAH)** ⭐

```powershell
# Windows File Explorer
cd d:\Akademik\diagrams
start index.html

# Atau dari PowerShell
Invoke-Item d:\Akademik\diagrams\index.html
```

**Apa yang akan dilihat:**
- Interactive tabs untuk navigasi
- Class diagram dengan preview
- Penjelasan lengkap setiap modul
- Panduan viewing dan tools
- Update log

---

### **Opsi 2: VS Code Markdown Preview** 📝

```powershell
# 1. Buka file diagram di VS Code
code d:\Akademik\diagrams\class_diagram.mmd

# 2. Tekan Ctrl+Shift+M untuk preview Markdown
# ATAU klik icon preview di top-right

# Diagram akan render otomatis dengan Mermaid syntax
```

---

### **Opsi 3: Mermaid Live Editor Online** 🌐

```powershell
# 1. Buka: https://mermaid.live/

# 2. Copy-paste isi dari class_diagram.mmd

# 3. Diagram akan render online
# 4. Bisa zoom, pan, dan export ke SVG/PNG
```

---

### **Opsi 4: Interactive PowerShell Menu** 🎮

```powershell
# Navigate ke project root
cd d:\Akademik

# Jalankan script
.\scripts\view-diagrams.ps1

# Pilih opsi:
# [1] View Class Diagram
# [5] View all diagrams
# [6] Export to PNG/SVG
# [8] Open Mermaid Live
```

---

## 📊 STRUKTUR DIAGRAM TERBARU

```
Sistem Akademik
│
├─ 👥 User Management
│  ├─ User (base class)
│  ├─ Admin
│  ├─ Dosen
│  └─ Mahasiswa
│
├─ 📚 Academic Core
│  ├─ Matakuliah (courses)
│  ├─ MatakuliahPrerequisite (through model)
│  └─ JadwalKuliah (schedules)
│
├─ 📝 KRS System
│  ├─ KRS (header record)
│  ├─ KRSDetail (individual courses + grades)
│  └─ Validators (chain of responsibility)
│
├─ 💰 Billing & Payment
│  ├─ Billing (invoices per semester)
│  └─ Payment (transaction records)
│
├─ ✅ Attendance
│  ├─ Attendance (QR scans)
│  └─ Status: Hadir / Terlambat
│
├─ 🔔 Notifications
│  ├─ Notification (event logs)
│  └─ Recipients: User, Email
│
└─ 📋 Audit & History
   └─ GradeHistory (grade changes tracking)
```

---

## 🔍 ENTITY RELATIONSHIP SUMMARY

### **Mahasiswa has many:**
- KRS (per semester)
- Billing (per semester)
- Attendance (per schedule)
- Notifications (event-based)

### **KRS contains:**
- KRSDetail (multiple courses)
- Each KRSDetail has:
  - Grade (nilai_angka & nilai_huruf)
  - GradeHistory (audit trail)

### **Course (Matakuliah):**
- Can have prerequisites (ManyToMany)
- Has multiple schedules (JadwalKuliah)
- Can be taught by multiple dosen

### **Billing & Payment:**
- One Billing per Mahasiswa per Semester
- Multiple Payment entries per Billing
- Status: UNPAID → PARTIAL → PAID

---

## 📝 MODUL YANG TERCAKUP SETIAP DIAGRAM

| Diagram | User | Academic | KRS | Billing | Attendance | Notify | History |
|---------|------|----------|-----|---------|------------|--------|---------|
| **Class** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Sequence (KRS)** | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| **Use Case** | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |

---

## 🛠️ TOOLS YANG DIPERSIAPKAN

1. **Mermaid (`.mmd` format)** ✅
   - Class diagram sudah updated
   - Native VS Code support
   - Online editor di mermaid.live

2. **PlantUML (`.puml` format)** ✅
   - Sequence & use case diagrams
   - Can export ke PNG/SVG/PDF
   - Server-based atau CLI

3. **HTML Viewer** ✅
   - Interactive interface
   - All modules documented
   - No installation needed

4. **PowerShell Script** ✅
   - Menu-driven
   - Quick access
   - One-command execution

---

## 📦 FILE-FILE YANG DIBUAT/DIUPDATE

```
diagrams/
├── class_diagram.mmd (UPDATED ✨)
│   └── Comprehensive dengan semua modul terbaru
├── sequence_validasi_krs.puml (existing)
├── usecase_diagram.puml (existing)
├── usecase_sequence_diagram.puml (existing)
├── README.md (CREATED ✨)
│   └── Documentation lengkap
└── index.html (CREATED ✨)
    └── Interactive viewer

scripts/
└── view-diagrams.ps1 (CREATED ✨)
    └── Menu-driven viewer & exporter
```

---

## 🎓 CONTOH KODE ENTITAS (dari models.py)

### User dengan Role:
```python
class User(AbstractUser):
    role = CharField(choices=[ADMIN, DOSEN, MAHASISWA])
```

### KRS Workflow:
```python
class KRS(models.Model):
    status = [DRAFT, SUBMITTED, APPROVED, REVISION]
    def submit(): ...
    def approve(dosen): ...
    def revise(dosen): ...
```

### Billing Auto-generation:
```python
class Billing(models.Model):
    status = [UNPAID, PARTIAL, PAID, OVERDUE]
    # Auto-generated every semester start
```

### Attendance with QR:
```python
class Attendance(models.Model):
    status = [HADIR, TERLAMBAT]  # Based on scan timing
```

---

## ✨ NEXT STEPS

Untuk update diagram di masa depan:

1. **Check models.py** untuk entitas baru
2. **Update class_diagram.mmd** dengan syntax Mermaid
3. **Test di mermaid.live** untuk syntax validation
4. **Update README.md** dengan:
   - New fields/entities
   - Changed relationships
   - Update log entry
5. **Export to PNG** menggunakan mmdc atau online tool
6. **Commit dengan message:** `docs: update UML diagrams - [date] - [description]`

---

## 📞 SUPPORT & RESOURCES

- **Mermaid Docs:** https://mermaid.js.org/
- **PlantUML Docs:** https://plantuml.com/
- **Django ORM:** https://docs.djangoproject.com/en/stable/topics/db/models/
- **Mermaid Live:** https://mermaid.live/

---

## 🎉 SUMMARY

✅ **Class diagram updated** dengan semua modul terbaru  
✅ **Documentation lengkap** dalam README.md  
✅ **Interactive HTML viewer** untuk easy access  
✅ **PowerShell script** untuk quick viewing  
✅ **4 opsi viewing** - pilih sesuai preference  

**👉 START HERE:** Buka `diagrams/index.html` atau jalankan `.\scripts\view-diagrams.ps1`

---

**Last Updated:** January 21, 2026  
**Status:** ✅ Complete & Ready to Use

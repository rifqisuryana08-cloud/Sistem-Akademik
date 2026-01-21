# 🚀 QUICK START - LIHAT DIAGRAM UPDATE

## ⚡ 30 Detik Start

### **Cara Tercepat (Recommended):**

**Windows Explorer:**
```
1. Buka folder: d:\Akademik\diagrams
2. Double-click: index.html
3. Selesai! Interactive viewer akan terbuka
```

**Atau PowerShell:**
```powershell
Invoke-Item d:\Akademik\diagrams\index.html
```

---

## 📋 OPSI VIEWING (Pilih Salah Satu)

### **1️⃣ HTML Viewer (PALING MUDAH) ⭐**
```
Waktu: 5 detik
Setup: Tidak perlu
Fitur: Interactive tabs, preview, documentation
👉 Jalankan: diagrams/index.html
```

### **2️⃣ VS Code Preview**
```
Waktu: 10 detik
Setup: Sudah ada di VS Code
Fitur: Native Mermaid support
👉 Jalankan: 
   - Open diagrams/class_diagram.mmd
   - Press Ctrl+Shift+M
```

### **3️⃣ Mermaid Live Online**
```
Waktu: 30 detik
Setup: Browser + internet
Fitur: Export PNG/SVG, editing, sharing
👉 Jalankan:
   - Buka https://mermaid.live/
   - Copy-paste dari diagrams/class_diagram.mmd
```

### **4️⃣ PowerShell Menu**
```
Waktu: 15 detik
Setup: Tidak perlu
Fitur: Menu-driven, multiple options
👉 Jalankan: .\scripts\view-diagrams.ps1
```

---

## 📊 YANG BARU DI DIAGRAM

✨ **Modul yang ditambahkan:**
- ✅ Billing & Payment (💰 Tagihan & Pembayaran)
- ✅ Attendance System (✅ Absensi QR)
- ✅ Notification System (🔔 Pemberitahuan)
- ✅ Grade History (📋 Audit Trail)
- ✅ Complete KRS Flow (📝 Workflow lengkap)

🎯 **Total Entitas:** 14+ classes  
🔗 **Total Relationships:** 25+ connections  
📚 **Modul Tercakup:** 7 modules  

---

## 📁 FILE-FILE YANG DIBUAT

```
diagrams/
├─ 📄 class_diagram.mmd        ← CLASS DIAGRAM (UPDATED ✨)
├─ 📄 README.md                ← Dokumentasi (NEW ✨)
├─ 🌐 index.html               ← HTML Viewer (NEW ✨)
└─ 📚 [existing puml files]

scripts/
└─ 🔧 view-diagrams.ps1        ← PowerShell Script (NEW ✨)

📄 DIAGRAM_UPDATE_GUIDE.md      ← Panduan lengkap (NEW ✨)
```

---

## 🎯 QUICK DEMO

**Entitas Utama:**
```
User
├─ Admin
├─ Dosen  
└─ Mahasiswa ─── KRS ─── KRSDetail ─── Grade
              ─── Billing ─── Payment
              ─── Attendance
              ─── Notification
              ─── GradeHistory
```

---

## 💡 TIPS

💬 **Ingin lihat diagram di zoom in/out?**
- Gunakan scroll wheel di Mermaid viewer

💬 **Ingin save sebagai gambar?**
- Di HTML viewer atau Mermaid Live → Right-click → Save As

💬 **Ingin edit & customize?**
- Buka `diagrams/class_diagram.mmd` di text editor

💬 **Ingin export ke PNG?**
```powershell
# Pakai PowerShell script
.\scripts\view-diagrams.ps1
# Pilih opsi [6] Export diagrams
```

---

## ✅ VERIFICATION

Diagram sudah:
- ✅ Updated dengan semua modul
- ✅ Tested syntax validity
- ✅ Documented lengkap
- ✅ Ready untuk sharing

---

## 📞 NEXT STEPS

**Ingin lihat sekarang?**
```powershell
# Opsi 1: Langsung buka HTML
Invoke-Item d:\Akademik\diagrams\index.html

# Opsi 2: Atau VS Code
code d:\Akademik\diagrams\class_diagram.mmd
# Tekan Ctrl+Shift+M
```

---

**Status:** ✅ Complete & Ready  
**Last Updated:** January 21, 2026

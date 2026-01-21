# UML Diagrams - Sistem Informasi Akademik

Dokumentasi lengkap diagram UML untuk sistem informasi akademik. Semua diagram diperbarui hingga Januari 2026 mencakup semua modul yang telah diimplementasikan.

## 📋 Daftar Diagram

### 1. **Class Diagram** (`class_diagram.mmd`)
Diagram yang menunjukkan struktur kelas dan relasi antar entitas dalam sistem.

**Modul yang Tercakup:**
- ✅ User Management (Admin, Dosen, Mahasiswa)
- ✅ Academic Core (Matakuliah, JadwalKuliah, MatakuliahPrerequisite)
- ✅ KRS - Course Registration System (KRS, KRSDetail)
- ✅ Billing & Payment (Billing, Payment)
- ✅ Attendance Tracking (Attendance, QR Code integration)
- ✅ Notifications (Notification system)
- ✅ Grade History Audit (GradeHistory)

**Entitas Utama:**
```
User (base)
├── Admin
├── Dosen
└── Mahasiswa

Matakuliah
├── Prasyarat (Prerequisites)
└── JadwalKuliah (Schedule)

KRS (Course Registration)
└── KRSDetail (Individual courses with grades)

Billing & Payment
├── Billing (per semester/mahasiswa)
└── Payment (transaction records)

Attendance
└── Scans dengan status (Hadir/Terlambat)

Supporting Models
├── Notification
└── GradeHistory (audit trail)
```

### 2. **Sequence Diagram - Validasi KRS** (`sequence_validasi_krs.puml`)
Menunjukkan alur validasi KRS berdasarkan chain of responsibility pattern.

**Alur:**
1. Student submits KRS
2. Validator chain processes checks
3. Dosen PA reviews and approves/revises

### 3. **Use Case Diagram** (`usecase_diagram.puml`)
Menampilkan interaksi actors (Mahasiswa, Dosen PA, Admin) dengan sistem.

### 4. **Use Case Sequence** (`usecase_sequence_diagram.puml`)
Kombinasi use case dan sequence diagram untuk flow tertentu.

---

## 🔍 Cara Melihat Diagram

### **Opsi 1: VS Code dengan Mermaid Extension (REKOMENDASI)**

1. Install extension **Mermaid Diagram Syntax Highlighting**:
   ```powershell
   # Atau install dari VS Code Marketplace
   code --install-extension bpruitt-goddard.mermaid-markdown-syntax-highlighting
   ```

2. Buka file diagram:
   - [class_diagram.mmd](class_diagram.mmd)
   - Diagram akan preview otomatis di VS Code

3. Gunakan **Markdown Preview Enhanced** untuk rendering yang lebih baik:
   - Install: `formulahendry.markdown-preview-enhanced`
   - Tekan `Ctrl+Shift+M` untuk preview

### **Opsi 2: Online Mermaid Editor**

1. Buka https://mermaid.live/
2. Copy-paste isi file diagram
3. Diagram akan render otomatis

### **Opsi 3: PlantUML untuk PUML Files**

1. Install PlantUML:
   ```powershell
   pip install plantuml
   ```

2. Render ke gambar:
   ```powershell
   plantuml diagrams/sequence_validasi_krs.puml -o output
   ```

### **Opsi 4: Docker (untuk PlantUML)**

```powershell
docker run --rm -v ${PWD}:/workspace plantuml/plantuml /workspace/diagrams/sequence_validasi_krs.puml
```

---

## 📝 Memperbarui Diagram

### Ketika Ada Modul Baru

1. **Tambahkan class/entity di diagram:**
   ```mermaid
   class NamaEntitas {
       +Field1 type
       +Field2 type
       --
       +method()
   }
   ```

2. **Tambahkan relasi:**
   ```mermaid
   Entitas1 "multiplicity1" -- "multiplicity2" Entitas2 : "relation"
   ```

3. **Edit file diagram:**
   - Open [class_diagram.mmd](class_diagram.mmd)
   - Update section yang sesuai
   - Lihat preview perubahan (Ctrl+Shift+M)

4. **Test diagram validity:**
   - Copy ke https://mermaid.live/ untuk verifikasi syntax
   - Fix error jika ada

### Struktur File Diagram

```
diagrams/
├── README.md (file ini)
├── class_diagram.mmd (Mermaid format - recommended)
├── sequence_validasi_krs.puml (PlantUML format)
├── usecase_diagram.puml (PlantUML format)
└── usecase_sequence_diagram.puml (PlantUML format)
```

---

## 🔄 Update Log - Januari 2026

| Tanggal | Modul | Perubahan |
|---------|-------|----------|
| Jan 21, 2026 | All | Comprehensive update dengan semua modul terbaru |
| | Billing & Payment | Ditambahkan ke class diagram |
| | Attendance | Ditambahkan ke class diagram |
| | Notifications | Ditambahkan ke class diagram |
| | Grade History | Ditambahkan tracking/audit trail |
| | KRS | Lengkapi dengan flow validation |

---

## 📊 Tools Rekomendasi

| Tool | Format | Kelebihan |
|------|--------|----------|
| **Mermaid** | `.mmd` | Native di GitHub, VS Code built-in support |
| **PlantUML** | `.puml` | Lebih detail, banyak diagram type |
| **Draw.io** | `.drawio` | GUI editor, export multiple formats |

---

## 🔗 Resources

- [Mermaid Documentation](https://mermaid.js.org/)
- [PlantUML Documentation](https://plantuml.com/)
- [Mermaid Live Editor](https://mermaid.live/)
- [Django Models Best Practices](https://docs.djangoproject.com/en/stable/topics/db/models/)

---

## ✅ Checklist Update

Sebelum push diagram baru:
- [ ] Syntax valid (test di mermaid.live atau plantuml.com)
- [ ] Semua entitas dari models.py tercakup
- [ ] Relasi dan multiplicity benar
- [ ] Documentation string updated
- [ ] Export sebagai gambar (optional) untuk dokumentasi

---

**Last Updated:** January 21, 2026  
**Maintainer:** Sistem Informasi Akademik Team

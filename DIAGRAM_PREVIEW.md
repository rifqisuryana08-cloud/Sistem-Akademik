# 🎨 DIAGRAM PREVIEW - Struktur Visual

## 📊 Class Diagram Structure

Berikut adalah preview dari diagram yang telah diupdate:

```
┌─────────────────────────────────────────────────────────────┐
│                   AKADEMIK SYSTEM                           │
│                    (January 2026)                           │
└─────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│ 👥 USER MANAGEMENT LAYER                                  │
├────────────────────────────────────────────────────────────┤
│                                                            │
│    ┌──────────┐                                           │
│    │   User   │                                           │
│    │ (Base)   │                                           │
│    └────┬─────┘                                           │
│         │                                                 │
│    ┌────┴────┬──────────┬──────────┐                      │
│    ▼         ▼          ▼          ▼                      │
│  ┌────┐  ┌────────┐  ┌────────┐  ┌─────────┐            │
│  │Admin    │ Dosen   │  │Mahasiswa │            │
│  └────┘  └────────┘  └────────┘  └─────────┘            │
│                                                            │
└────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│ 📚 ACADEMIC CORE LAYER                                    │
├────────────────────────────────────────────────────────────┤
│                                                            │
│   ┌──────────────┐         ┌─────────────────┐           │
│   │ Matakuliah   │◄────────│ Prerequisite    │           │
│   │ - kode       │ ManyToMany  (through)     │           │
│   │ - nama       │         └─────────────────┘           │
│   │ - sks        │                                         │
│   └──────┬───────┘                                         │
│          │ 1:many                                          │
│          ▼                                                 │
│   ┌──────────────────┐                                    │
│   │  JadwalKuliah    │                                    │
│   │ - hari           │                                    │
│   │ - jam_mulai      │                                    │
│   │ - jam_selesai    │                                    │
│   │ - ruangan        │                                    │
│   │ - semester       │                                    │
│   └──────────────────┘                                    │
│                                                            │
└────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│ 📝 KRS (COURSE REGISTRATION) LAYER                        │
├────────────────────────────────────────────────────────────┤
│                                                            │
│   Mahasiswa (1)──►KRS (Many)                              │
│                    │                                       │
│              Status:                                       │
│              DRAFT                                         │
│              ├─► SUBMITTED                                │
│              │   ├─► APPROVED ✓                           │
│              │   └─► REVISION (needs update)              │
│              │       └─► resubmit...                      │
│                                                            │
│              ┌──────────────────┐                          │
│              │   KRSDetail      │                          │
│              │ (via M2M)        │◄───┐                    │
│              │ - nilai_angka    │    │                    │
│              │ - nilai_huruf    │    │ FK                 │
│              │ - matakuliah     │    │                    │
│              └──────┬───────────┘    │                    │
│                     │ OneToOne       │                    │
│                     ▼                │                    │
│         ┌──────────────────────┐     │                    │
│         │   GradeHistory       │     │                    │
│         │ (Audit Trail)        │     │                    │
│         │ - old_value          │     │                    │
│         │ - new_value          │     │                    │
│         │ - changed_by: User   │     │                    │
│         │ - changed_at         │     │                    │
│         │ - reason             │     │                    │
│         └──────────────────────┘     │                    │
│                                     Matakuliah            │
│                                                            │
└────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│ 💰 BILLING & PAYMENT LAYER                                │
├────────────────────────────────────────────────────────────┤
│                                                            │
│   Mahasiswa (1)──►Billing (Many)                          │
│                   Status:                                  │
│                   ├─ UNPAID (new)                         │
│                   ├─ PARTIAL (partial payment)            │
│                   ├─ PAID (fully paid)                    │
│                   └─ OVERDUE (past due_date)              │
│                   │                                        │
│                   ▼ (1:Many)                              │
│              ┌──────────────┐                             │
│              │   Payment    │                             │
│              │ - amount     │                             │
│              │ - method     │                             │
│              │ - trx_id     │                             │
│              │ - status     │                             │
│              └──────────────┘                             │
│                                                            │
└────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│ ✅ ATTENDANCE LAYER                                        │
├────────────────────────────────────────────────────────────┤
│                                                            │
│   Mahasiswa (1)──────┐                                    │
│                      ▼                                     │
│              ┌──────────────────┐                         │
│              │  Attendance      │                         │
│              │ (QR-based)       │                         │
│              │ - scanned_at     │                         │
│              │ - status         │                         │
│              │   ├─ HADIR       │                         │
│              │   └─ TERLAMBAT   │                         │
│              │ - message        │                         │
│              └────────┬─────────┘                         │
│                       │ (1:Many)                          │
│                       ▼                                    │
│              JadwalKuliah                                 │
│              (Scheduled class)                            │
│                                                            │
└────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│ 🔔 NOTIFICATIONS LAYER                                    │
├────────────────────────────────────────────────────────────┤
│                                                            │
│   Event Triggers:                                          │
│   ├─ KRS submitted / approved / revised                   │
│   ├─ Payment due reminder                                 │
│   ├─ Schedule changes                                     │
│   └─ Grade updates                                        │
│                                                            │
│              ┌──────────────────┐                         │
│              │  Notification    │                         │
│              │ - recipient      │◄─ User/Email            │
│              │ - subject        │                         │
│              │ - message        │                         │
│              │ - type           │                         │
│              │ - status         │                         │
│              │   ├─ PENDING     │                         │
│              │   ├─ SENT        │                         │
│              │   └─ FAILED      │                         │
│              │ - extra_data     │                         │
│              └──────────────────┘                         │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## 📈 RELATIONSHIP DIAGRAM

```
                        User (Abstract)
                       /     |     \
                    /        |        \
                Admin      Dosen    Mahasiswa
                                    /   |   \
                                  /     |     \
                               KRS  Billing  Attendance
                               /|      |         |
                              / |      |         |
                        KRSDetail |   Payment  JadwalKuliah
                             |    |            
                             └────┘
                         GradeHistory
                         (Audit Trail)
                         
                    Notification
                   (Event System)
```

---

## 🔑 KEY ENTITIES

| Entity | Purpose | Fields | Status |
|--------|---------|--------|--------|
| **User** | Base auth | username, email, role | ✅ Updated |
| **Mahasiswa** | Student profile | nim, angkatan, prodi | ✅ Updated |
| **Matakuliah** | Courses | kode, nama, sks | ✅ Updated |
| **KRS** | Course registration | semester, status | ✅ Updated |
| **KRSDetail** | Individual course grade | nilai_angka, nilai_huruf | ✅ Updated |
| **Billing** | Invoice | semester, amount, due_date | ✅ **NEW** |
| **Payment** | Payment record | amount, method, trx_id | ✅ **NEW** |
| **Attendance** | Attendance record | scanned_at, status | ✅ **NEW** |
| **Notification** | Event notification | subject, message, type | ✅ **NEW** |
| **GradeHistory** | Audit trail | old_value, new_value, reason | ✅ **NEW** |

---

## 🔄 WORKFLOW FLOWS

### KRS Workflow:
```
Mahasiswa selects courses
    ↓
Creates KRS (DRAFT)
    ↓
Submits KRS (SUBMITTED)
    ↓
Dosen PA reviews
    ├─ APPROVED ✓ (goes to academic system)
    └─ REVISION 🔄 (back to DRAFT for editing)
```

### Billing Workflow:
```
Semester starts
    ↓
Auto-generate Billing
    ↓
Mahasiswa makes Payment
    ↓
Status updates:
├─ UNPAID → PARTIAL → PAID ✓
└─ or OVERDUE ⚠️
```

### Attendance Workflow:
```
Lecturer generates QR (with JWT token)
    ↓
Mahasiswa scans QR
    ↓
System validates:
├─ < 15 min from start → HADIR ✓
├─ 15-30 min from start → TERLAMBAT ⚠️
└─ > 30 min → REJECT ❌
```

---

## 📊 STATISTICS

```
Total Entities:       14+
Total Attributes:     80+
Total Relationships:  25+
Total Methods:        15+

By Category:
- User Management:     3 entities
- Academic System:     3 entities
- KRS System:          3 entities (+ validators)
- Billing System:      2 entities
- Attendance System:   1 entity
- Notification System: 1 entity
- Audit System:        1 entity
```

---

## ✅ VALIDATION RULES (Built-in)

### KRS Validation:
- ✅ Prerequisite check (student must have passed prerequisites)
- ✅ Credit limit (SKS limit per semester)
- ✅ Schedule conflict (no overlapping classes)
- ✅ IPK minimum (must maintain minimum GPA)
- ✅ Grade requirements (some courses require specific grades)

### Attendance Validation:
- ✅ Schedule exists
- ✅ Class happening today
- ✅ Student enrolled in course for semester
- ✅ No duplicate scan same day
- ✅ Timing validation (Hadir vs Terlambat)

### Payment Validation:
- ✅ Billing exists
- ✅ Amount matches
- ✅ Signature valid (HMAC-SHA256)
- ✅ Transaction ID unique

---

## 🎯 USE CASES SUPPORTED

| Use Case | Entities | Status |
|----------|----------|--------|
| Register courses (KRS) | KRS, KRSDetail, Validators | ✅ |
| View academic transcript | KRSDetail, GradeHistory | ✅ |
| Track attendance | Attendance, JadwalKuliah | ✅ |
| Pay tuition | Billing, Payment | ✅ |
| Receive notifications | Notification, Event Triggers | ✅ |
| Audit grade changes | GradeHistory | ✅ |
| View schedule | JadwalKuliah | ✅ |

---

**Preview Status:** Complete ✅  
**Last Updated:** January 21, 2026  
**Diagram Format:** Mermaid (.mmd)  
**Full Diagram:** See `diagrams/class_diagram.mmd`

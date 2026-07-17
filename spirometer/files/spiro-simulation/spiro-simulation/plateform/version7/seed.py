"""
seed.py — Wipes and repopulates the DB with demo data.
Run: python seed.py
"""
from database import SessionLocal, init_db
import models, auth

init_db()
db = SessionLocal()

# ── PRE-REGISTERED DEVICES ────────────────────────────────────────
DEVICES = [
    "SPIRO-001", "SPIRO-002", "SPIRO-003", "SPIRO-004", "SPIRO-005",
    "SPIRO-006", "SPIRO-007", "SPIRO-008", "SPIRO-009", "SPIRO-010",
    "SPIRO-011", "SPIRO-012", "SPIRO-013", "SPIRO-014", "SPIRO-015",
    "SPIRO-016", "SPIRO-017", "SPIRO-018", "SPIRO-019", "SPIRO-020",
]

print("=== Devices ===")
for did in DEVICES:
    existing = db.query(models.Device).filter(models.Device.device_id == did).first()
    if existing:
        print(f"  [skip] {did} already exists")
        continue
    db.add(models.Device(device_id=did))
    db.commit()
    print(f"  [ok]   Registered {did}")

# ── USERS ─────────────────────────────────────────────────────────
USERS = [
    {"first_name": "Karim",   "last_name": "Benali",  "password": "1234", "role": "doctor", "device_id": None},
    {"first_name": "Omar",    "last_name": "Hamza",   "password": "1234", "role": "coach",  "device_id": None},
    {"first_name": "Yassine", "last_name": "Meziane", "password": "1234", "role": "other",  "device_id": "SPIRO-001"},
    {"first_name": "Sara",    "last_name": "Kaci",    "password": "1234", "role": "other",  "device_id": "SPIRO-002"},
    {"first_name": "Karim",   "last_name": "Boudali", "password": "1234", "role": "other",  "device_id": "SPIRO-003"},
    {"first_name": "Omar",    "last_name": "Tahir",   "password": "1234", "role": "other",  "device_id": "SPIRO-004"},
]

print("\n=== Users ===")
created = {}
for u in USERS:
    username = f"{u['last_name']}_{u['first_name']}"
    existing = db.query(models.User).filter(models.User.username == username).first()
    if existing:
        print(f"  [skip] {username} already exists")
        created[username] = existing
        continue

    user = models.User(
        first_name=u["first_name"],
        last_name=u["last_name"],
        username=username,
        password_hash=auth.hash_password(u["password"]),
        role=u["role"],
        device_id=u["device_id"],
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    created[username] = user

    if u["device_id"]:
        device = db.query(models.Device).filter(models.Device.device_id == u["device_id"]).first()
        if device:
            device.assigned_to = user.id
            db.commit()

    print(f"  [ok]   {u['role']:8s} → {username}  {u['device_id'] or ''}")

# ── RELATIONSHIPS ─────────────────────────────────────────────────
LINKS = [
    ("Benali_Karim",  "Meziane_Yassine"),
    ("Benali_Karim",  "Kaci_Sara"),
    ("Benali_Karim",  "Boudali_Karim"),
    ("Hamza_Omar",    "Kaci_Sara"),
    ("Hamza_Omar",    "Tahir_Omar"),
]

print("\n=== Relationships ===")
for doc_name, pat_name in LINKS:
    doc = created.get(doc_name)
    pat = created.get(pat_name)
    if not doc or not pat:
        print(f"  [skip] missing user for {doc_name} ↔ {pat_name}")
        continue
    existing = db.query(models.Relationship).filter(
        models.Relationship.doctor_id  == doc.id,
        models.Relationship.patient_id == pat.id
    ).first()
    if existing:
        print(f"  [skip] {doc_name} ↔ {pat_name} already linked")
        continue
    db.add(models.Relationship(doctor_id=doc.id, patient_id=pat.id))
    db.commit()
    print(f"  [ok]   {doc_name} ↔ {pat_name}")

db.close()
print("\n" + "─"*52)
print("Demo accounts (all passwords: 1234)")
print("─"*52)
print(f"  {'Name':<22} {'Role':<10} {'Device'}")
print("─"*52)
for u in USERS:
    print(f"  {u['first_name']+' '+u['last_name']:<22} {u['role']:<10} {u['device_id'] or '—'}")
print("─"*52)
print(f"\nPre-registered devices: {', '.join(DEVICES)}")
print(f"Available (unassigned): SPIRO-005 through SPIRO-020")

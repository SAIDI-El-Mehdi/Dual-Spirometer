from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


class Device(Base):
    """
    Pre-registered spirometer devices.
    An admin inserts rows here before patients can sign up.
    assigned_to stores the user id once a patient claims the device.
    """
    __tablename__ = "devices"

    device_id     = Column(String, primary_key=True, index=True)
    assigned_to   = Column(Integer, nullable=True)
    # No FK constraint here — avoids circular dependency with User table
    registered_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f"<Device id={self.device_id} assigned_to={self.assigned_to}>"


class User(Base):
    __tablename__ = "users"

    id            = Column(Integer, primary_key=True, index=True, autoincrement=True)
    first_name    = Column(String, nullable=False)
    last_name     = Column(String, nullable=False)
    username      = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)

    role          = Column(String, nullable=False)
    # "doctor" | "coach" | "other"
    # "other" = potential patient/athlete; their displayed title (Patient
    # vs Athlete) is NOT stored here -- it's contextual, derived from
    # whoever linked them (doctor -> shown as "patient", coach -> shown
    # as "athlete"). The same "other" account can be linked by both a
    # doctor and a coach at once, appearing as patient to one and
    # athlete to the other.

    device_id     = Column(String, nullable=True)
    # Stores the device_id string — null for doctors and coaches

    created_at    = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    linked_patients = relationship(
        "Relationship",
        foreign_keys="Relationship.doctor_id",
        back_populates="doctor",
        cascade="all, delete-orphan"
    )
    linked_doctors = relationship(
        "Relationship",
        foreign_keys="Relationship.patient_id",
        back_populates="patient",
        cascade="all, delete-orphan"
    )
    tests = relationship("Test", back_populates="patient", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User id={self.id} username={self.username} role={self.role}>"


class Relationship(Base):
    __tablename__ = "relationships"
    __table_args__ = (
        UniqueConstraint("doctor_id", "patient_id", name="uq_doctor_patient"),
    )

    id         = Column(Integer, primary_key=True, autoincrement=True)
    doctor_id  = Column(Integer, ForeignKey("users.id"), nullable=False)
    patient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    linked_at  = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    doctor  = relationship("User", foreign_keys=[doctor_id],  back_populates="linked_patients")
    patient = relationship("User", foreign_keys=[patient_id], back_populates="linked_doctors")

    def __repr__(self):
        return f"<Relationship doctor={self.doctor_id} patient={self.patient_id}>"


class Test(Base):
    __tablename__ = "tests"

    id             = Column(Integer, primary_key=True, autoincrement=True)
    patient_id     = Column(Integer, ForeignKey("users.id"), nullable=False)
    recorded_at    = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    duration_ms    = Column(Integer, nullable=True)
    fvc            = Column(Float, nullable=True)
    fev1           = Column(Float, nullable=True)
    pef            = Column(Float, nullable=True)
    fev1_fvc_ratio = Column(Float, nullable=True)
    samples        = Column(Text, nullable=False)

    patient = relationship("User", back_populates="tests")

    def __repr__(self):
        return f"<Test id={self.id} patient={self.patient_id} fvc={self.fvc}>"

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import models, schemas, auth

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/register", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def register(body: schemas.RegisterRequest, db: Session = Depends(get_db)):
    """
    Public sign up endpoint.
    - Doctors/coaches: device_id not required
    - "Other" (future patient/athlete): device_id required and must exist
      and be unassigned. Their real title (patient vs athlete) is decided
      later, contextually, by whoever links them -- not chosen here.
    """
    username = f"{body.last_name}_{body.first_name}"

    if db.query(models.User).filter(models.User.username == username).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail=f"A user named {body.first_name} {body.last_name} already exists")

    if body.role in ("doctor", "coach"):
        if body.device_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="Doctors and coaches cannot be assigned a device")

    if body.role == "other":
        if not body.device_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="A device ID is required")
        device = db.query(models.Device).filter(models.Device.device_id == body.device_id).first()
        if not device:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"Device '{body.device_id}' is not registered in the system")
        if device.assigned_to is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                detail=f"Device '{body.device_id}' is already assigned to another user")

    user = models.User(
        first_name=body.first_name,
        last_name=body.last_name,
        username=username,
        password_hash=auth.hash_password(body.password),
        role=body.role,
        device_id=body.device_id if body.role == "other" else None,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    if body.role == "other" and body.device_id:
        device.assigned_to = user.id
        db.commit()

    return user


@router.get("/patients", response_model=List[schemas.UserSummary])
def get_my_patients(
    current_user: models.User = Depends(auth.require_medical),
    db: Session = Depends(get_db)
):
    """
    Doctor/coach only — returns linked patients/athletes.

    The returned role is CONTEXTUAL, not the stored value: every linked
    person has role="other" in the database; here we relabel them
    "patient" if the caller is a doctor, "athlete" if the caller is a
    coach. The same person can appear as "patient" to one doctor and
    "athlete" to a different coach at the same time.
    """
    rels = db.query(models.Relationship).filter(
        models.Relationship.doctor_id == current_user.id
    ).all()
    ids = [r.patient_id for r in rels]
    users = db.query(models.User).filter(models.User.id.in_(ids)).all()

    contextual_role = "patient" if current_user.role == "doctor" else "athlete"
    return [
        schemas.UserSummary(
            id=u.id, first_name=u.first_name, last_name=u.last_name,
            username=u.username, role=contextual_role
        )
        for u in users
    ]


@router.post("/link", response_model=schemas.MessageResponse, status_code=status.HTTP_201_CREATED)
def link_patient(
    body: schemas.LinkRequest,
    current_user: models.User = Depends(auth.require_medical),
    db: Session = Depends(get_db)
):
    patient = db.query(models.User).filter(models.User.id == body.patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    if patient.role != "other":
        raise HTTPException(status_code=400, detail="Target user is not a linkable patient/athlete account")

    existing = db.query(models.Relationship).filter(
        models.Relationship.doctor_id  == current_user.id,
        models.Relationship.patient_id == body.patient_id
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Already linked")

    db.add(models.Relationship(doctor_id=current_user.id, patient_id=body.patient_id))
    db.commit()

    contextual_role = "patient" if current_user.role == "doctor" else "athlete"
    return {"message": f"{patient.first_name} {patient.last_name} linked successfully as {contextual_role}"}


@router.delete("/unlink/{patient_id}", response_model=schemas.MessageResponse)
def unlink_patient(
    patient_id: int,
    current_user: models.User = Depends(auth.require_medical),
    db: Session = Depends(get_db)
):
    link = db.query(models.Relationship).filter(
        models.Relationship.doctor_id  == current_user.id,
        models.Relationship.patient_id == patient_id
    ).first()
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")
    db.delete(link)
    db.commit()
    return {"message": "Patient unlinked successfully"}


@router.get("/search/{username}", response_model=schemas.UserSummary)
def search_user(
    username: str,
    current_user: models.User = Depends(auth.require_medical),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(
        models.User.username == username,
        models.User.role == "other"
    ).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"No patient found with username '{username}'")

    contextual_role = "patient" if current_user.role == "doctor" else "athlete"
    return schemas.UserSummary(
        id=user.id, first_name=user.first_name, last_name=user.last_name,
        username=user.username, role=contextual_role
    )


@router.get("/devices", response_model=List[schemas.DeviceOut])
def list_devices(
    current_user: models.User = Depends(auth.require_medical),
    db: Session = Depends(get_db)
):
    """Doctor/coach only — list all registered devices and their assignment status."""
    return db.query(models.Device).all()

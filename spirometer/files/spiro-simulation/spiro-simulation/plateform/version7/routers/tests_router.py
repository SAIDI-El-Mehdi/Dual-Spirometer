from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
import models, schemas, auth

router = APIRouter(prefix="/tests", tags=["Tests"])


@router.get("/my", response_model=List[schemas.TestSummary])
def get_my_tests(
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(models.Test).filter(
        models.Test.patient_id == current_user.id
    ).order_by(models.Test.recorded_at.desc()).all()


@router.get("/patient/{patient_id}", response_model=List[schemas.TestSummary])
def get_patient_tests(
    patient_id: int,
    current_user: models.User = Depends(auth.require_medical),
    db: Session = Depends(get_db)
):
    link = db.query(models.Relationship).filter(
        models.Relationship.doctor_id  == current_user.id,
        models.Relationship.patient_id == patient_id
    ).first()
    if not link:
        raise HTTPException(status_code=403, detail="You are not linked to this patient")

    return db.query(models.Test).filter(
        models.Test.patient_id == patient_id
    ).order_by(models.Test.recorded_at.desc()).all()


@router.get("/{test_id}", response_model=schemas.TestOut)
def get_test_detail(
    test_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    test = db.query(models.Test).filter(models.Test.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")

    if current_user.role == "other":
        if test.patient_id != current_user.id:
            raise HTTPException(status_code=403, detail="You can only access your own tests")
    else:
        link = db.query(models.Relationship).filter(
            models.Relationship.doctor_id  == current_user.id,
            models.Relationship.patient_id == test.patient_id
        ).first()
        if not link:
            raise HTTPException(status_code=403, detail="You are not linked to this patient")

    return test


@router.delete("/{test_id}", response_model=schemas.MessageResponse)
def delete_test(
    test_id: int,
    current_user: models.User = Depends(auth.get_current_user),
    db: Session = Depends(get_db)
):
    test = db.query(models.Test).filter(models.Test.id == test_id).first()
    if not test:
        raise HTTPException(status_code=404, detail="Test not found")

    if current_user.role == "other" and test.patient_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only delete your own tests")

    if current_user.role in ("doctor", "coach"):
        link = db.query(models.Relationship).filter(
            models.Relationship.doctor_id  == current_user.id,
            models.Relationship.patient_id == test.patient_id
        ).first()
        if not link:
            raise HTTPException(status_code=403, detail="You are not linked to this patient")

    db.delete(test)
    db.commit()
    return {"message": f"Test {test_id} deleted"}

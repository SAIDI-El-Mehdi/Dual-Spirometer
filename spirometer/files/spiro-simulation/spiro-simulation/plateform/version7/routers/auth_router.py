from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
import models, schemas, auth

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=schemas.TokenResponse)
def login(body: schemas.LoginRequest, db: Session = Depends(get_db)):
    """
    Login using first name + last name + password.
    Internally builds LastName_FirstName to look up the user.
    """
    username = f"{body.last_name.strip().capitalize()}_{body.first_name.strip().capitalize()}"
    user = db.query(models.User).filter(
        models.User.username == username
    ).first()

    # Fallback: try exact case in case capitalize doesn't match
    if not user:
        user = db.query(models.User).filter(
            models.User.first_name.ilike(body.first_name.strip()),
            models.User.last_name.ilike(body.last_name.strip())
        ).first()

    if not user or not auth.verify_password(body.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect name or password"
        )

    token = auth.create_token(user)
    return schemas.TokenResponse(
        access_token=token,
        token_type="bearer",
        role=user.role,
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
    )


@router.get("/me", response_model=schemas.UserOut)
def get_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

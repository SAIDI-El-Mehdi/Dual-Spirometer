from pydantic import BaseModel, validator
from typing import List, Optional
from datetime import datetime


# ── AUTH ─────────────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    first_name: str
    last_name:  str
    password:   str


class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    role:         str
    user_id:      int
    username:     str
    first_name:   str
    last_name:    str


# ── USERS ────────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    first_name: str
    last_name:  str
    password:   str
    role:       str       # "doctor" | "coach" | "patient" | "athlete"
    device_id:  Optional[str] = None   # required for patient/athlete, null for doctor/coach

    @validator("role")
    def role_valid(cls, v):
        allowed = {"doctor", "coach", "other"}
        if v.lower() not in allowed:
            raise ValueError(f"role must be one of: {allowed}")
        return v.lower()

    @validator("first_name", "last_name")
    def name_not_empty(cls, v):
        if not v.strip():
            raise ValueError("Name fields cannot be empty")
        return v.strip().capitalize()


class UserOut(BaseModel):
    id:         int
    first_name: str
    last_name:  str
    username:   str
    role:       str
    device_id:  Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True


class UserSummary(BaseModel):
    id:         int
    first_name: str
    last_name:  str
    username:   str
    role:       str

    class Config:
        orm_mode = True


class LinkRequest(BaseModel):
    patient_id: int


# ── DEVICES ───────────────────────────────────────────────────────────────────

class DeviceOut(BaseModel):
    device_id:   str
    assigned_to: Optional[int]

    class Config:
        orm_mode = True


# ── TESTS ────────────────────────────────────────────────────────────────────

class PushRequest(BaseModel):
    """
    New CSV-aligned payload — mirrors the row written by export_csv.m:
    DEVICE_ID, Q1, Q2, ..., QN, FVC, FEV1, PEF, FEV1_FVC_pct, t_transmit

    No per-sample timestamps: the platform assumes a fixed 100 Hz
    acquisition rate (see device_router.SAMPLE_RATE_HZ), so sample index
    alone reconstructs time. FVC/FEV1/PEF/ratio are computed upstream
    (MATLAB simulation today, ESP32 firmware later) and are NOT
    recomputed server-side — the platform trusts these values as-is.
    """
    device_id:      str
    flows:          List[float]
    fvc:            float
    fev1:           float
    pef:            float
    fev1_fvc_ratio: float          # percentage, e.g. 36.51 for 36.51%
    t_transmit_s:   float          # delay between end-of-test and upload finishing

    @validator("flows")
    def flows_not_empty(cls, v):
        if len(v) == 0:
            raise ValueError("flows list cannot be empty")
        return v

    @validator("t_transmit_s")
    def t_transmit_non_negative(cls, v):
        if v < 0:
            raise ValueError("t_transmit_s cannot be negative")
        return v


class TestOut(BaseModel):
    id:             int
    patient_id:     int
    recorded_at:    datetime
    duration_ms:    Optional[int]
    fvc:            Optional[float]
    fev1:           Optional[float]
    pef:            Optional[float]
    fev1_fvc_ratio: Optional[float]
    samples:        str

    class Config:
        orm_mode = True


class TestSummary(BaseModel):
    id:             int
    patient_id:     int
    recorded_at:    datetime
    duration_ms:    Optional[int]
    fvc:            Optional[float]
    fev1:           Optional[float]
    pef:            Optional[float]
    fev1_fvc_ratio: Optional[float]

    class Config:
        orm_mode = True


# ── GENERIC ───────────────────────────────────────────────────────────────────

class MessageResponse(BaseModel):
    message: str

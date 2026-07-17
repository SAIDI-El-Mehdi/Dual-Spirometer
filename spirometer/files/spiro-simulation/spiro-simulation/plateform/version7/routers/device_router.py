import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from database import get_db
import models, schemas

router = APIRouter(prefix="/device", tags=["Device"])

# Fixed acquisition rate — known and shared by the firmware/simulation and
# the platform. Since the CSV carries no per-sample timestamps, this
# constant is what lets the platform reconstruct sample i's time as
# i * (1000 / SAMPLE_RATE_HZ) ms. Must stay in sync with the model's
# native rate (export_csv.m / build_spiroflow_simulink.m: FixedStep = 0.01 s).
SAMPLE_RATE_HZ = 100


# ── SAMPLE RECONSTRUCTION ───────────────────────────────────────────────────

def rebuild_timed_samples(flows: list) -> list:
    """
    Reconstruct {t_ms, flow_ls} pairs from a raw flow array for storage
    and frontend graphing (Chart.js curve). FVC/FEV1/PEF/ratio are NOT
    recomputed here — they arrive precomputed in the push payload
    (MATLAB simulation today, ESP32 firmware later) and are trusted
    as-is per the CSV architecture.
    """
    step_ms = 1000.0 / SAMPLE_RATE_HZ
    return [
        {"t_ms": round(i * step_ms), "flow_ls": q}
        for i, q in enumerate(flows)
    ]


# ── ENDPOINTS ─────────────────────────────────────────────────────────────────

@router.get("/ping")
def ping():
    """
    Lightweight connectivity check.
    ESP32 calls this on startup to verify the server is reachable
    before attempting to log in and push data.
    Returns 200 OK immediately.
    """
    return {"status": "ok", "message": "SpiroSync server is reachable"}


@router.post("/push", response_model=schemas.TestSummary, status_code=status.HTTP_201_CREATED)
def push_data(
    body: schemas.PushRequest,
    db: Session = Depends(get_db)
):
    """
    Main ingestion endpoint — called after a test finishes uploading.

    Flow:
    1. Device/bridge calls POST /device/push with the CSV-derived payload
       (device_id + raw flow array + FVC/FEV1/PEF/ratio already computed
       upstream)
    2. Server identifies the patient/athlete purely from device_id
       (no login step — mirrors a real ESP32, which only knows its own
       hardcoded ID, not a username/password)
    3. Server stores the test as-is -- no recomputation
    4. recorded_at is back-dated by t_transmit_s so it reflects when the
       test actually finished, not when the upload happened to arrive

    NOTE — security tradeoff: anyone who knows a valid device_id can push
    data attributed to that patient; there is no proof of identity beyond
    the device_id itself. Acceptable for a low-cost embedded device with
    no credential storage, but worth revisiting (e.g. a per-device secret
    issued at registration) before any real deployment.
    """
    patient = db.query(models.User).filter(models.User.device_id == body.device_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No patient/athlete is registered with device_id '{body.device_id}'"
        )

    duration_ms = round(len(body.flows) * 1000 / SAMPLE_RATE_HZ)

    # Frontend/graphing still wants {t_ms, flow_ls} pairs -- rebuilt from
    # the fixed 100 Hz rate, not recomputed/integrated.
    samples_list = rebuild_timed_samples(body.flows)

    # The CSV's t_transmit_s is "how long it took from end-of-test to
    # end-of-upload". Subtracting it from "now" (upload-received time)
    # gives the true end-of-test time, instead of naively using the
    # upload-arrival timestamp.
    recorded_at = datetime.now(timezone.utc) - timedelta(seconds=body.t_transmit_s)

    test = models.Test(
        patient_id=patient.id,
        recorded_at=recorded_at,
        duration_ms=duration_ms,
        fvc=body.fvc,
        fev1=body.fev1,
        pef=body.pef,
        # The CSV/export_csv.m sends FEV1/FVC as a percentage (e.g. 36.88
        # for 36.88%), but the existing frontend (spirometer_platform_v8.html)
        # was built expecting a 0-1 fraction everywhere -- it multiplies by
        # 100 for display (e.g. line 684, 912, 1166, 1304) and compares
        # against 0.70 / 0.60 thresholds for color-coding (line 625, 912,
        # 1166). Converting here, once, keeps that existing frontend logic
        # working unmodified instead of editing a dozen call sites.
        fev1_fvc_ratio=body.fev1_fvc_ratio / 100,
        samples=json.dumps(samples_list)   # store as JSON string
    )

    db.add(test)
    db.commit()
    db.refresh(test)
    return test

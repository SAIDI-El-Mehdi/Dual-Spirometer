import socket
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from routers import auth_router, users_router, tests_router, device_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    print("\n" + "═" * 52)
    print("  SpiroSync API started successfully")
    print("═" * 52)
    try:
        local_ip = socket.gethostbyname(socket.gethostname())
    except Exception:
        local_ip = "127.0.0.1"
    print(f"  Local IP   : http://{local_ip}:8000")
    print(f"  Swagger UI : http://{local_ip}:8000/docs")
    print(f"  ESP32 host : {local_ip}")
    print("═" * 52 + "\n")
    yield


app = FastAPI(
    title="SpiroSync API",
    description="Backend for the SpiroSync pulmonary analysis platform.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(users_router.router)
app.include_router(tests_router.router)
app.include_router(device_router.router)


@app.get("/", tags=["Root"])
def root():
    return {"status": "running", "project": "SpiroSync", "version": "1.0.0", "docs": "/docs"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from src.core.config import SERVER_HOST, SERVER_PORT, BASE_DIR
from src.api.routes_chat import router as chat_router
from src.api.routes_docs import router as docs_router
from src.api.routes_watchdog import router as watchdog_router, get_monitor
from src.api.routes_dashboard import router as dashboard_router
from src.api.routes_audit import router as audit_router

app = FastAPI(
    title="Amarbhaw Power (APPL) - Offline AI & DPR Watchdog System",
    description="Offline Grounded AI Document Assistant and Autonomous DPR Watchdog for EPC Projects",
    version="2.4.0"
)

# Enable CORS for LAN access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(chat_router)
app.include_router(docs_router)
app.include_router(watchdog_router)
app.include_router(dashboard_router)
app.include_router(audit_router)

# Mount frontend files
frontend_dir = BASE_DIR / "frontend"
if (frontend_dir / "static").exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir / "static")), name="static")

@app.get("/")
def serve_dashboard():
    index_file = frontend_dir / "index.html"
    return FileResponse(str(index_file))

# Direct PDF and Zip Download Endpoints
@app.get("/download/security-note")
def download_security_note():
    return FileResponse(str(BASE_DIR / "Security_Note.pdf"), filename="Security_Note.pdf", media_type="application/pdf")

@app.get("/download/scaleup-plan")
def download_scaleup_plan():
    return FileResponse(str(BASE_DIR / "Scaleup_Plan.pdf"), filename="Scaleup_Plan.pdf", media_type="application/pdf")

@app.get("/download/setup-guide")
def download_setup_guide():
    return FileResponse(str(BASE_DIR / "Setup_Guide.pdf"), filename="Setup_Guide.pdf", media_type="application/pdf")

@app.get("/download/code-zip")
def download_code_zip():
    return FileResponse(str(BASE_DIR / "APPL_Offline_AI_Assignment.zip"), filename="APPL_Offline_AI_Assignment.zip", media_type="application/zip")

@app.on_event("startup")
def on_startup():
    print(f"Starting APPL Offline AI Server on {SERVER_HOST}:{SERVER_PORT}")
    # Start the DPR Watchdog background directory listener
    monitor = get_monitor()
    monitor.start()

@app.on_event("shutdown")
def on_shutdown():
    print("Shutting down APPL Offline AI Server...")
    monitor = get_monitor()
    monitor.stop()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.main:app", host=SERVER_HOST, port=SERVER_PORT, reload=False)

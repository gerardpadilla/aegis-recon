"""
Aegis-Recon Backend - FastAPI Application
"""
import tempfile
from pathlib import Path
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse

from app.config import DEFAULT_SCOPE_CIDR, USER_AGENT
from app.services.nmap_parser import parse_nmap_xml
from app.services.export_module import export_to_json, export_to_csv
from app.services.ai_advisor import get_ai_recommendations, recommendations_to_dict
from app.services.process_manager import process_manager
from app.models.schemas import ScopeConfig, ExportRequest

# In-memory state (replace with DB for production)
scan_data_store: dict = {}
scope_store: list = [DEFAULT_SCOPE_CIDR]
console_log_store: list = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    append_console_log("Aegis-Recon ready. Import Nmap XML to begin.", "info")
    yield
    await process_manager.kill_all()


app = FastAPI(
    title="Aegis-Recon API",
    description="OSINT and Reconnaissance Platform API",
    version="2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Scope ---
@app.get("/api/scope")
async def get_scope():
    return {"cidr_ranges": scope_store}


@app.post("/api/scope")
async def set_scope(config: ScopeConfig):
    global scope_store
    try:
        from app.services.scope_validator import ScopeValidator
        ScopeValidator(config.cidr_ranges)
        scope_store = config.cidr_ranges
        return {"success": True, "cidr_ranges": scope_store}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# --- Nmap Import ---
@app.post("/api/scan/import")
async def import_nmap_scan(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".xml"):
        raise HTTPException(status_code=400, detail="Only .xml files (Nmap output) are accepted")

    try:
        content = await file.read()
        with tempfile.NamedTemporaryFile(suffix=".xml", delete=False) as tmp:
            tmp.write(content)
            tmp_path = tmp.name

        try:
            data = parse_nmap_xml(tmp_path)
        finally:
            Path(tmp_path).unlink(missing_ok=True)

        global scan_data_store
        for host in data.get("hosts", []):
            recs = get_ai_recommendations(host)
            host["ai_recommendations"] = recommendations_to_dict(recs)

        # Sync topology node data with hosts (include AI recs)
        for node in data.get("topology_nodes", []):
            host = next((h for h in data["hosts"] if h["ip"] == node["id"]), None)
            if host:
                node["data"] = host

        scan_data_store = data

        append_console_log(
            f"Imported {file.filename}: {data['scan_info']['total_hosts']} hosts, "
            f"{sum(len(h.get('ports', [])) for h in data.get('hosts', []))} open ports",
            "info",
        )

        return {
            "success": True,
            "message": f"Imported {data['scan_info']['total_hosts']} hosts",
            "hosts_count": data["scan_info"]["total_hosts"],
            "topology_nodes": len(data.get("topology_nodes", [])),
            "data": data,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse Nmap XML: {str(e)}")


# --- Clear / Reset ---
@app.post("/api/scan/clear")
async def clear_scan_data():
    global scan_data_store
    host_count = len(scan_data_store.get("hosts", []))
    scan_data_store = {}
    append_console_log(f"Cleared dashboard. Removed {host_count} hosts.", "info")
    return {"success": True, "message": "Scan data cleared"}


# --- Dashboard Data ---
@app.get("/api/scan/data")
async def get_scan_data():
    return scan_data_store if scan_data_store else {
        "scan_info": {"total_hosts": 0, "up_hosts": 0},
        "hosts": [],
        "topology_nodes": [],
        "topology_edges": [],
    }


# --- AI Recommendations ---
@app.get("/api/ai/recommendations/{ip}")
async def get_recommendations(ip: str):
    hosts = scan_data_store.get("hosts", [])
    host = next((h for h in hosts if h["ip"] == ip), None)
    if not host:
        raise HTTPException(status_code=404, detail=f"Host {ip} not found")
    recs = get_ai_recommendations(host)
    return {"ip": ip, "recommendations": recommendations_to_dict(recs)}


# --- Export ---
@app.post("/api/export")
async def export_data(req: ExportRequest):
    if req.format == "json":
        return PlainTextResponse(
            export_to_json(req.data),
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=aegis-recon-export.json"},
        )
    elif req.format == "csv":
        return PlainTextResponse(
            export_to_csv(req.data),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=aegis-recon-export.csv"},
        )
    raise HTTPException(status_code=400, detail="Format must be json or csv")


# --- Kill Switch ---
@app.post("/api/safety/kill")
async def kill_all_scans():
    result = await process_manager.kill_all()
    return {"success": True, "killed": result["killed"], "errors": result["errors"]}


@app.get("/api/safety/processes")
async def list_running_processes():
    processes = await process_manager.list_processes()
    return {"processes": processes}


# --- Console Log (for live view) ---
@app.get("/api/console/logs")
async def get_console_logs():
    return {"logs": console_log_store[-500:]}  # Last 500


def append_console_log(msg: str, level: str = "info"):
    entry = {"timestamp": datetime.utcnow().isoformat() + "Z", "level": level, "message": msg}
    console_log_store.append(entry)
    return entry


# --- Config ---
@app.get("/api/config")
async def get_config():
    return {
        "user_agent": USER_AGENT,
        "default_scope": DEFAULT_SCOPE_CIDR,
    }


# --- Health ---
@app.get("/health")
async def health():
    return {"status": "ok"}

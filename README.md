# Aegis-Recon v2.0

A modular OSINT and active reconnaissance web platform featuring an analytical AI advisor and interactive network topology visualization.

> **⚠️ Educational Use Only** — This tool is designed for authorized security testing and cybersecurity education. See [SECURITY.md](SECURITY.md) for important legal and ethical guidelines.

## Features

- **Nmap XML Import** — Import scan results and instantly populate the dashboard
- **Interactive Topology Map** — Force-directed graph (Vis.js) of discovered hosts
- **AI Analytical Advisor** — Junior Pentest Mentor with service-specific recommendations (enum4linux-ng, nikto, etc.)
- **Export Modules** — Export findings to JSON or CSV
- **Ethical Safety Framework** — Scope validator, kill switch, transparent user-agents

## Quick Start

```bash
# 1. Backend
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env   # Optional: configure API keys
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 2. Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Visit **http://localhost:5173**

## Try It

1. Run `nmap -sV -oX scan.xml 192.168.1.0/24` (or use `backend/sample_scan.xml`)
2. Click **Import Nmap XML** and select your `.xml` file
3. Click nodes on the topology map or "View AI" in the asset table to see AI recommendations

## Project Structure

```
aegis-recon/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app
│   │   ├── services/
│   │   │   ├── nmap_parser.py
│   │   │   ├── ai_advisor.py
│   │   │   ├── scope_validator.py
│   │   │   ├── export_module.py
│   │   │   └── process_manager.py
│   │   └── models/
│   ├── sample_scan.xml
│   └── requirements.txt
├── frontend/                 # React + Vite + Vis.js
├── SECURITY.md
└── .env.example
```

## Development Roadmap

| Phase | Focus | Status |
|-------|-------|--------|
| Phase 1 | Core Engine (Nmap parser, scope, export) | ✅ |
| Phase 2 | Web Interface (React, FastAPI) | ✅ |
| Phase 3 | Interactive Maps (Vis.js) | ✅ |
| Phase 4 | AI Integration (OpenAI/Ollama) | 🔲 |

### Future Improvements

- **Live Console streaming** — Wire Scapy/DNS scan output to the console in real time

## License

MIT — For educational and authorized testing only.

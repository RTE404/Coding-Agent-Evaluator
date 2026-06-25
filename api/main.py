import asyncio
import os
import subprocess
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

# Configure paths
ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT_DIR / "output"
CHARTS_DIR = OUTPUT_DIR / "charts"
REPORTS_DIR = OUTPUT_DIR / "reports"

app = FastAPI(title="Evaluation Framework API")

# Enable CORS for Vite frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static directories
app.mount("/static/charts", StaticFiles(directory=str(CHARTS_DIR)), name="charts")
app.mount("/static/reports", StaticFiles(directory=str(REPORTS_DIR)), name="reports")

@app.get("/api/data")
async def get_dashboard_data():
    """Returns the latest evaluation data and chart images."""
    if not CHARTS_DIR.exists():
        return {"charts": [], "leaderboard": ""}

    # Find the most recent timestamped charts folder
    chart_folders = [f for f in CHARTS_DIR.iterdir() if f.is_dir()]
    if not chart_folders:
        return {"charts": [], "leaderboard": ""}

    latest_folder = max(chart_folders, key=lambda p: p.name)
    
    # Get all PNG images inside
    chart_files = [
        f"/static/charts/{latest_folder.name}/{p.name}"
        for p in latest_folder.glob("*.png")
    ]

    # Read leaderboard markdown
    lb_path = REPORTS_DIR / "leaderboard.md"
    leaderboard = ""
    if lb_path.exists():
        leaderboard = lb_path.read_text(encoding="utf-8")

    return {
        "latest_run": latest_folder.name,
        "charts": chart_files,
        "leaderboard": leaderboard
    }

@app.get("/api/stream-run")
async def stream_run():
    """Executes main.py and streams the terminal output via SSE."""
    
    async def log_generator():
        # Using subprocess to run the evaluation
        process = await asyncio.create_subprocess_exec(
            sys.executable, "main.py",
            cwd=str(ROOT_DIR),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )

        try:
            while True:
                line = await process.stdout.readline()
                if not line:
                    break
                
                # Decode and strip the line
                text = line.decode('utf-8', errors='replace').rstrip('\r\n')
                # Send the line via SSE
                yield {"data": text}
                
            await process.wait()
            yield {"data": "[PROCESS_COMPLETE]"}
        except asyncio.CancelledError:
            process.terminate()
            raise

    return EventSourceResponse(log_generator())

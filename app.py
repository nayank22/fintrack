from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import uuid
import asyncio

from services.github import analyze_github_profile
from services.audit import audit_live_app
from services.market import generate_market_report, generate_resume_points

app = FastAPI(title="Developer Career Intelligence System")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# In-memory store for demo purposes
audit_db = {}

class AuditRequest(BaseModel):
    github_identifier: str
    live_url: Optional[str] = None

class ResumeRequest(BaseModel):
    github_identifier: str

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/audit")
async def run_audit(req: AuditRequest):
    # Run github scrape and optionally live audit concurrently
    tasks = [analyze_github_profile(req.github_identifier)]
    if req.live_url:
        tasks.append(audit_live_app(req.live_url))

    results = await asyncio.gather(*tasks)
    github_data = results[0]

    audit_data = None
    if len(results) > 1:
        audit_data = results[1]

    if "error" in github_data:
        return {"error": github_data["error"]}

    market_report = generate_market_report(github_data, audit_data)

    audit_id = str(uuid.uuid4())
    audit_record = {
        "audit_id": audit_id,
        "github_data": github_data,
        "audit_data": audit_data,
        "market_report": market_report
    }

    audit_db[audit_id] = audit_record

    return audit_record

@app.get("/audit/{audit_id}")
async def get_audit(audit_id: str):
    if audit_id in audit_db:
        return audit_db[audit_id]
    return {"error": "Audit not found"}

@app.post("/rewrite-resume")
async def rewrite_resume(req: ResumeRequest):
    github_data = await analyze_github_profile(req.github_identifier)
    if "error" in github_data:
        return {"error": "Failed to analyze GitHub profile for resume."}

    resume_points = generate_resume_points(github_data)
    return {"resume_points": resume_points}

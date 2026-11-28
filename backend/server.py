#!/usr/bin/env python3
"""SyncMyDevices local API. Run: uvicorn backend.server:app --reload."""
from __future__ import annotations
import json, os, secrets, sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
PUBLIC, DB_PATH = ROOT / "public", Path(os.environ.get("SYNCMYDEVICES_DB", Path(__file__).with_name("syncmydevices.db")))
def now(): return datetime.now(timezone.utc).isoformat()
@contextmanager
def db():
    con = sqlite3.connect(DB_PATH); con.row_factory = sqlite3.Row; con.execute("PRAGMA foreign_keys=ON")
    try: yield con; con.commit()
    finally: con.close()
def init_db():
    with db() as c: c.executescript("""
CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT UNIQUE NOT NULL,password_hash TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id TEXT NOT NULL REFERENCES users(id),expires_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS devices(id TEXT PRIMARY KEY,user_id TEXT NOT NULL REFERENCES users(id),installation_id TEXT NOT NULL,name TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ('active','paused')),selected_categories TEXT NOT NULL,created_at TEXT NOT NULL,last_seen_at TEXT NOT NULL,UNIQUE(user_id,installation_id));
CREATE TABLE IF NOT EXISTS subscriptions(id TEXT PRIMARY KEY,device_id TEXT NOT NULL REFERENCES devices(id),endpoint TEXT,status TEXT NOT NULL,subscribed_at TEXT NOT NULL,paused_at TEXT);
CREATE TABLE IF NOT EXISTS sync_events(event_id TEXT PRIMARY KEY,device_id TEXT NOT NULL REFERENCES devices(id),received_at TEXT NOT NULL,payload_json TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS commands(id TEXT PRIMARY KEY,device_id TEXT NOT NULL REFERENCES devices(id),type TEXT NOT NULL,state TEXT NOT NULL,created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS sync_events_device_time ON sync_events(device_id, received_at DESC);"""); c.execute("DELETE FROM sync_events WHERE received_at < ?", ((datetime.now(timezone.utc)-timedelta(days=30)).isoformat(),))
def device_json(row): return {"id":row["id"],"name":row["name"],"status":row["status"],"categories":json.loads(row["selected_categories"]),"createdAt":row["created_at"],"lastSeen":row["last_seen_at"]}
class Enrollment(BaseModel):
    installationId:str=Field(min_length=16,max_length=128); name:str=Field(min_length=1,max_length=80)
    categories:list[Literal["metadata","connectivity","battery","storage","notifications","location","media_devices","capabilities"]]=[]
    subscriptionEndpoint:str|None=Field(None,max_length=4096)
class Sync(BaseModel): eventId:str=Field(min_length=16,max_length=128); collectedAt:str; data:dict
class Command(BaseModel): type:Literal["pause","resume","notify"]
app=FastAPI(title="SyncMyDevices local API",version="0.1.0")
allowed_origins = [origin.strip() for origin in os.environ.get("SYNCMYDEVICES_CORS_ORIGINS", "").split(",") if origin.strip()]
if allowed_origins:
    app.add_middleware(CORSMiddleware, allow_origins=allowed_origins, allow_methods=["GET", "POST"], allow_headers=["content-type", "x-syncmydevices-version"])
app.mount("/assets",StaticFiles(directory=PUBLIC),name="assets")
@app.on_event("startup")
def start(): init_db()
@app.get("/")
def home(): return FileResponse(PUBLIC/"index.html")
@app.get("/sw.js")
def worker(): return FileResponse(PUBLIC/"sw.js",headers={"Cache-Control":"no-cache"},media_type="application/javascript")
@app.get("/dashboard")
def dashboard(): return FileResponse(ROOT/"dashboard"/"index.html")
@app.post("/api/devices",status_code=201)
def enroll(body:Enrollment):
    user_id = "local-" + body.installationId
    with db() as c: c.execute("INSERT OR IGNORE INTO users VALUES(?,?,?,?)", (user_id, user_id, "", now()))
    timestamp=now()
    with db() as c:
        row=c.execute("SELECT * FROM devices WHERE user_id=? AND installation_id=?",(user_id,body.installationId)).fetchone()
        if row: device_id=row["id"]; c.execute("UPDATE devices SET name=?,selected_categories=?,status='active',last_seen_at=? WHERE id=?",(body.name,json.dumps(body.categories),timestamp,device_id))
        else: device_id=secrets.token_urlsafe(18); c.execute("INSERT INTO devices VALUES(?,?,?,?,'active',?,?,?)",(device_id,user_id,body.installationId,body.name,json.dumps(body.categories),timestamp,timestamp))
        if body.subscriptionEndpoint: c.execute("INSERT INTO subscriptions VALUES(?,?,?,'active',?,NULL)",(secrets.token_urlsafe(18),device_id,body.subscriptionEndpoint,timestamp))
        row=c.execute("SELECT * FROM devices WHERE id=?",(device_id,)).fetchone()
    return device_json(row)
@app.post("/api/devices/{device_id}/sync",status_code=202)
def sync(device_id:str,body:Sync):
    with db() as c:
        row=c.execute("SELECT * FROM devices WHERE id=?",(device_id,)).fetchone()
        if not row: raise HTTPException(404,"Device not found")
        if row["status"]!="active": raise HTTPException(409,"Device is paused")
        allowed=set(json.loads(row["selected_categories"]))|{"categories","collectedAt"}; extra=set(body.data)-allowed
        if extra: raise HTTPException(422,"Unapproved categories: "+", ".join(sorted(extra)))
        c.execute("INSERT OR IGNORE INTO sync_events VALUES(?,?,?,?)",(body.eventId,device_id,now(),body.model_dump_json())); c.execute("UPDATE devices SET last_seen_at=? WHERE id=?",(now(),device_id))
    return {"accepted":True,"eventId":body.eventId}
@app.get("/api/devices")
def devices():
    with db() as c: rows=c.execute("SELECT * FROM devices ORDER BY last_seen_at DESC").fetchall()
    return {"devices":[device_json(row) for row in rows]}
@app.get("/api/devices/{device_id}")
def detail(device_id:str):
    with db() as c:
        row=c.execute("SELECT * FROM devices WHERE id=?",(device_id,)).fetchone()
        if not row: raise HTTPException(404,"Device not found")
        events=c.execute("SELECT event_id,received_at,payload_json FROM sync_events WHERE device_id=? ORDER BY received_at DESC LIMIT 50",(device_id,)).fetchall()
    result=device_json(row); result["events"]=[{"id":e["event_id"],"at":e["received_at"],"data":json.loads(e["payload_json"])} for e in events]; return result
@app.post("/api/devices/{device_id}/commands")
def command(device_id:str,body:Command):
    with db() as c:
        row=c.execute("SELECT id FROM devices WHERE id=?",(device_id,)).fetchone()
        if not row: raise HTTPException(404,"Device not found")
        status="paused" if body.type=="pause" else "active"
        if body.type in {"pause","resume"}: c.execute("UPDATE devices SET status=? WHERE id=?",(status,device_id))
        command_id=secrets.token_urlsafe(18); c.execute("INSERT INTO commands VALUES(?,?,?,'queued',?)",(command_id,device_id,body.type,now()))
    return {"id":command_id,"status":status,"state":"queued"}

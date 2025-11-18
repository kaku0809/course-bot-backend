import json
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

DB_PATH = Path("db.json")

app = FastAPI()

# отдаем статические файлы
app.mount("/static", StaticFiles(directory="webapp"), name="static")


def load_db():
    if not DB_PATH.exists():
        return {}
    return json.loads(DB_PATH.read_text(encoding="utf-8"))


def save_db(data):
    DB_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


@app.get("/app")
async def get_app():
    return FileResponse("webapp/index.html")


@app.post("/api/check_access")
async def check_access(request: Request):
    body = await request.json()
    tg_id = str(body.get("tg_id"))
    db = load_db()
    user = db.get(tg_id, {"has_access": False})
    return JSONResponse({"has_access": user.get("has_access", False)})


@app.post("/api/grant_access")
async def grant_access(request: Request):
    body = await request.json()
    tg_id = str(body.get("tg_id"))
    db = load_db()
    db[tg_id] = {"has_access": True}
    save_db(db)
    return JSONResponse({"ok": True})

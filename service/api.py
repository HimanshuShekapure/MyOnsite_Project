from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse, HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uuid

from aidoc.pipeline import Pipeline
from aidoc.config import settings
from aidoc.scaling.cache import Cache
from aidoc.scaling.compute import init_ray_if_needed, run_pipeline_remote


app = FastAPI(title="AI Document Processing Service")
pipeline = Pipeline()
app.mount("/static", StaticFiles(directory="service/static"), name="static")
cache = Cache(settings.redis_url) if settings.messaging_backend != "none" else None


@app.get("/health")
def health():
    return {"status": "ok", "env": settings.environment}


@app.post("/process")
async def process_document(file: UploadFile = File(...), language: str = "en"):
    file_id = str(uuid.uuid4())
    stored_rel_path = f"uploads/{file_id}_{file.filename}"
    contents = await file.read()
    pipeline.storage.save(stored_rel_path, contents)
    result = pipeline.process_file(pipeline.storage._full_path(stored_rel_path), language=language)
    return JSONResponse(
        content={
            "text": result.text,
            "entities": result.entities,
            "metadata": result.metadata,
            "issues": [
                {"code": i.code, "message": i.message, "severity": i.severity, "context": i.context}
                for i in result.issues
            ],
            "classification": result.classification,
            "tables": result.tables,
            "relations": result.relations,
        }
    )


@app.post("/submit")
async def submit_document(file: UploadFile = File(...), language: str = "en", priority: bool = False):
    file_id = str(uuid.uuid4())
    stored_rel_path = f"uploads/{file_id}_{file.filename}"
    contents = await file.read()
    pipeline.storage.save(stored_rel_path, contents)
    full_path = pipeline.storage._full_path(stored_rel_path)

    job_id = str(uuid.uuid4())
    # Priority path: compute immediately via Ray if configured; else fallback local
    if settings.compute_backend == "ray":
        init_ray_if_needed()
        ref = run_pipeline_remote.remote(Pipeline, full_path, language)
        cache and cache.set_json(f"job:{job_id}", {"status": "running"}, ttl_sec=3600)
        # Store Ray object ref id is not stable across processes; we keep a simple running flag
        # Client will poll /result which computes if not ready
    else:
        cache and cache.set_json(f"job:{job_id}", {"status": "queued"}, ttl_sec=3600)

    return {"job_id": job_id, "status": "submitted", "priority": priority}


@app.get("/result/{job_id}")
def get_result(job_id: str, language: str = "en"):
    data = cache.get_json(f"job:{job_id}") if cache else None
    if data and data.get("status") == "done":
        return data
    # If not done, try to compute on-demand (simple fallback)
    # In a real system we'd retrieve stored path from a job store; here we cannot
    return JSONResponse(content={"job_id": job_id, "status": data["status"] if data else "unknown"}, status_code=202)


@app.get("/")
def root():
    return FileResponse("service/static/index.html", media_type="text/html")



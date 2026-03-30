"""S08: Web interface accepts ScrapeQuery. S20: Serve web interface. S27: Display ScrapeResult."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from src.pipeline import run_pipeline
from src.output import RESULTS_DIR

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"

app = FastAPI(title="AI Web Scraper")


@app.get("/", response_class=HTMLResponse)
async def index():
    """S20: Serve the web interface HTML page."""
    html_path = TEMPLATES_DIR / "index.html"
    return HTMLResponse(content=html_path.read_text())


@app.post("/scrape")
async def scrape(request: Request):
    """S08: Accept ScrapeQuery from web form. S27: Return results as JSON."""
    data = await request.json()
    raw_text = data.get("query", "").strip()

    if not raw_text:
        return JSONResponse({"error": "Query text is required"}, status_code=400)

    try:
        query, result, records = await run_pipeline(raw_text)

        # S27: Format response for web display
        return JSONResponse({
            "query_id": query.query_id,
            "status": query.status,
            "total_records": result.total_records,
            "deduplicated_count": result.deduplicated_count,
            "target_urls_scraped": result.target_urls_scraped,
            "target_urls_failed": result.target_urls_failed,
            "json_file": f"/download/{query.query_id}.json",
            "csv_file": f"/download/{query.query_id}.csv",
            "records": [
                {"record_id": r.record_id, "source_url": r.source_url, "fields": r.fields}
                for r in records
            ],
        })
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/download/{filename}")
async def download(filename: str):
    """Serve result files for download."""
    path = RESULTS_DIR / filename
    if path.exists():
        return FileResponse(path, filename=filename)
    return JSONResponse({"error": "File not found"}, status_code=404)

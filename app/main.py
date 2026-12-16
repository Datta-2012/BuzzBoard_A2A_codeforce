import logging
import os

import uvicorn
from fastapi import FastAPI, HTTPException

from app.graph.workflow import zylo_graph
from app.models.schemas import BusinessBrief


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("zylo")

DEPLOYMENT_MODE = os.getenv("DEPLOYMENT_MODE", "dev")

app = FastAPI(
    title="BuzzBoard Zylo Multi-Agent Pipeline",
    version="1.0.0",
)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/generate")
def generate(brief: BusinessBrief):
    try:
        result = zylo_graph.invoke(
            {"brief": brief.model_dump()}
        )
        return {
            "input": brief.model_dump(),
            "output": result["final_output"],
            "evaluation": result["evaluation"],
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc


# ============================================================
# ✅ ENTRY POINT
# ============================================================
if __name__ == "__main__":
    port = int(os.getenv("PORT", 8050))
    logger.info(f"Starting server on port {port} (mode={DEPLOYMENT_MODE})")
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=False)
"""FastAPI interface for NBA player statistics."""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, UploadFile
from pydantic import BaseModel, ConfigDict

from package_3r.nba_analysis import analyze_nba_data

app = FastAPI(
    title="NBA Player Performance Analytics API",
    description="Analyze historical NBA player statistics.",
)


class AnalysisOptions(BaseModel):
    """Query parameters for NBA analysis."""

    model_config = ConfigDict(extra="forbid")

    analysis: str = "overview"
    season: str | None = None
    metric: str | None = None
    min_games: int | None = None
    top_n: int | None = None
    player_a: str | None = None
    player_b: str | None = None
    player_name: str | None = None


@app.get("/health")
def health():
    """Return the health status of the backend."""
    return {"status": "ok"}


@app.post("/predict")
def predict(
    file: UploadFile,
    options: Annotated[AnalysisOptions, Query()],
):
    """Analyze an uploaded NBA CSV file."""
    try:
        return analyze_nba_data(
            file.file,
            **options.model_dump(exclude_none=True),
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error

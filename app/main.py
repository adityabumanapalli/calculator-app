"""Calculator API: the entry point that wires together the API, database and UI."""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from fastapi.staticfiles import StaticFiles
from sqlalchemy import delete, select, text
from sqlalchemy.orm import Session

from app.calculator import CalculationError, evaluate
from app.database import Base, engine, get_db
from app.models import Calculation
from app.schemas import CalculationRequest, CalculationResponse

STATIC_DIR = Path(__file__).parent / "static"

# Reusable type: "a database session provided by get_db()"
DbSession = Annotated[Session, Depends(get_db)]


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Create tables on startup if they don't exist yet.
    # (Bigger projects use a migration tool such as Alembic instead.)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Calculator API", version="1.0.0", lifespan=lifespan)


@app.get("/health", tags=["ops"])
def health(db: DbSession) -> dict[str, str]:
    """Used by Docker and hosting platforms to check the app and database are up."""
    db.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.post(
    "/api/calculate",
    response_model=CalculationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["calculator"],
)
def calculate(request: CalculationRequest, db: DbSession) -> Calculation:
    """Calculate an expression and save it to the history."""
    try:
        result = evaluate(request.expression)
    except CalculationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    calculation = Calculation(expression=request.expression.strip(), result=result)
    db.add(calculation)
    db.commit()
    db.refresh(calculation)
    return calculation


@app.get("/api/history", response_model=list[CalculationResponse], tags=["calculator"])
def get_history(
    db: DbSession, limit: Annotated[int, Query(ge=1, le=100)] = 20
) -> list[Calculation]:
    """Return the most recent calculations, newest first."""
    query = select(Calculation).order_by(Calculation.id.desc()).limit(limit)
    return list(db.scalars(query))


@app.delete("/api/history", status_code=status.HTTP_204_NO_CONTENT, tags=["calculator"])
def clear_history(db: DbSession) -> Response:
    """Delete all saved calculations."""
    db.execute(delete(Calculation))
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# Serve the UI (index.html, CSS, JS). Mounted last so the API routes above take priority.
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")

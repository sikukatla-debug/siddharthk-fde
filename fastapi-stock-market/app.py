"""A local FastAPI dashboard backed by SQLite. Prices are fictional INR paise."""
import os
import secrets
import sqlite3
from collections.abc import Iterator
from contextlib import asynccontextmanager, closing
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Response
from fastapi.responses import FileResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Venue = Literal["NSE", "BSE"]
Symbol = Annotated[str, StringConstraints(pattern=r"^[A-Z][A-Z0-9.-]{0,19}$")]
Price = Annotated[int, Field(strict=True, gt=0, le=1_000_000_000)]
bearer = HTTPBearer(auto_error=False)


class QuoteValues(BaseModel):
    model_config = ConfigDict(extra="forbid")
    price_paise: Price
    exchange: Venue


class Quote(QuoteValues):
    symbol: Symbol


class PriceChange(BaseModel):
    model_config = ConfigDict(extra="forbid")
    price_paise: Price


def database_path() -> Path:
    default = Path(__file__).with_name("quotes.sqlite3")
    return Path(os.environ.get("MARKET_DB", str(default)))


def connect() -> sqlite3.Connection:
    db = sqlite3.connect(database_path(), timeout=5, check_same_thread=False)
    db.row_factory = sqlite3.Row
    return db


@asynccontextmanager
async def lifespan(_: FastAPI):
    with closing(connect()) as db, db:
        # Serialize first startup. Deleting a demo row must survive a restart.
        db.execute("BEGIN IMMEDIATE")
        if db.execute("PRAGMA user_version").fetchone()[0] == 0:
            db.execute("""CREATE TABLE quotes (
                symbol TEXT PRIMARY KEY, price_paise INTEGER NOT NULL CHECK(price_paise > 0),
                exchange TEXT NOT NULL CHECK(exchange IN ('NSE','BSE')))""")
            db.executemany("INSERT INTO quotes VALUES (?, ?, ?)", [
                ("HAL", 420000, "NSE"), ("INFY", 150000, "BSE"), ("TCS", 350000, "NSE")
            ])
            db.execute("PRAGMA user_version = 1")
    yield


app = FastAPI(title="Paper Quote Desk", lifespan=lifespan)


def connection() -> Iterator[sqlite3.Connection]:
    # One request owns one connection. Write routes commit before responding.
    with closing(connect()) as db:
        yield db


DB = Annotated[sqlite3.Connection, Depends(connection)]


def require_editor(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]
) -> str:
    expected = os.environ.get("QUOTE_EDITOR_TOKEN")
    if not expected:
        raise HTTPException(503, "Set QUOTE_EDITOR_TOKEN to enable edits")
    if credentials is None or not secrets.compare_digest(
        credentials.credentials.encode(), expected.encode()
    ):
        raise HTTPException(401, "Editor credentials required",
                            headers={"WWW-Authenticate": "Bearer"})
    return "paper-desk-editor"


def lookup(db: sqlite3.Connection, symbol: str) -> dict:
    row = db.execute("SELECT * FROM quotes WHERE symbol = ?", (symbol,)).fetchone()
    if row is None:
        raise HTTPException(404, "Quote not found")
    return dict(row)


@app.get("/", include_in_schema=False)
def dashboard() -> FileResponse:
    return FileResponse(Path(__file__).with_name("dashboard.html"))


@app.get("/api/quotes", response_model=list[Quote])
def list_quotes(db: DB, exchange: Venue | None = None,
                limit: Annotated[int, Query(ge=1, le=100)] = 100):
    rows = db.execute("""SELECT * FROM quotes WHERE (? IS NULL OR exchange = ?)
                         ORDER BY symbol LIMIT ?""", (exchange, exchange, limit))
    return [dict(row) for row in rows]


@app.get("/api/quotes/{symbol}", response_model=Quote)
def get_quote(symbol: Symbol, db: DB, response: Response,
              x_request_id: Annotated[str | None, Header(max_length=80, pattern=r"^[A-Za-z0-9._-]+$")] = None):
    # A caller-supplied trace label is metadata. It grants no permissions.
    if x_request_id:
        response.headers["X-Request-ID"] = x_request_id
    return lookup(db, symbol)


@app.post("/api/quotes", response_model=Quote, status_code=201,
          dependencies=[Depends(require_editor)])
def create_quote(quote: Quote, db: DB, response: Response):
    try:
        with db:
            db.execute("INSERT INTO quotes VALUES (?, ?, ?)",
                       (quote.symbol, quote.price_paise, quote.exchange))
    except sqlite3.IntegrityError as error:
        raise HTTPException(409, "Symbol already exists") from error
    response.headers["Location"] = f"/api/quotes/{quote.symbol}"
    return quote


@app.put("/api/quotes/{symbol}", response_model=Quote,
         dependencies=[Depends(require_editor)])
def replace_quote(symbol: Symbol, values: QuoteValues, db: DB):
    with db:
        db.execute("UPDATE quotes SET price_paise = ?, exchange = ? WHERE symbol = ?",
                   (values.price_paise, values.exchange, symbol))
        return lookup(db, symbol)


@app.patch("/api/quotes/{symbol}", response_model=Quote,
           dependencies=[Depends(require_editor)])
def change_price(symbol: Symbol, change: PriceChange, db: DB):
    with db:
        db.execute("UPDATE quotes SET price_paise = ? WHERE symbol = ?",
                   (change.price_paise, symbol))
        return lookup(db, symbol)


@app.delete("/api/quotes/{symbol}", status_code=204, dependencies=[Depends(require_editor)])
def delete_quote(symbol: Symbol, db: DB) -> Response:
    with db:
        count = db.execute("DELETE FROM quotes WHERE symbol = ?", (symbol,)).rowcount
        if count == 0:
            raise HTTPException(404, "Quote not found")
    return Response(status_code=204)

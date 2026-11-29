# FastAPI for a paper stock-market dashboard

**First experiment:** Open the dashboard and note HAL at ₹4,200. Change its price through the API explorer. Within five seconds the dashboard should show ₹4,250. Refreshing the page or restarting the backend preserves the edit.

## 1. Follow one price from browser to database

An **API** is a contract between programs. Here the contract says which HTTP requests the backend accepts, what JSON it returns, and how it reports failure. The frontend draws the table and pie chart. FastAPI routes requests to Python functions. Those functions read or write SQLite, a database stored in a local file. Uvicorn is the server process that listens for connections and runs the FastAPI application.

```mermaid
sequenceDiagram
    participant B as Browser dashboard
    participant U as Uvicorn
    participant A as FastAPI route
    participant D as SQLite
    B->>U: GET /api/quotes?exchange=NSE
    U->>A: Call application
    A->>D: Select matching rows
    D-->>A: HAL and TCS
    A-->>U: Validated quote list
    U-->>B: 200 OK with JSON
    B->>B: Update table and exchange counts
```

**REST** stands for *Representational State Transfer*. It is an architectural style for designing services. HTTP is the protocol used here; JSON is the representation we send over it. A request includes a method, a URL, headers and sometimes a body. A response includes a status, headers and sometimes a body.

A **resource** is something clients can address, such as the collection of quotes or one HAL quote. The URL identifies it. The **endpoint** in this guide means the combination of method and route. Thus `GET /api/quotes` and `POST /api/quotes` share a URL and perform different operations. Resource nouns make that convention easy to read. For example, use `POST /api/quotes` for creation rather than inventing `/createStockPrice`. A resource can also represent an order or a portfolio.

## 2. Install and run locally

Use Python 3.11+ and uv from the repository root:

```sh
cd fastapi-stock-market
uv venv --python 3.11
uv pip install -r requirements.txt
```

`uv pip install fastapi` installs the framework. `uv pip install "fastapi[standard]"` adds the standard server and CLI dependencies. The requirements file installs the latter plus the HTTP test client.

**Windows PowerShell**, in the lab directory:

```powershell
$env:QUOTE_EDITOR_TOKEN = [guid]::NewGuid().ToString("N")
.\.venv\Scripts\fastapi.exe dev app.py --host 127.0.0.1 --port 8000
```

**Ubuntu Bash**, in the lab directory:

```bash
source .venv/bin/activate
export QUOTE_EDITOR_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
fastapi dev app.py --host 127.0.0.1 --port 8000
```

Open [the dashboard](http://127.0.0.1:8000/), [interactive Swagger docs](http://127.0.0.1:8000/docs), or [the JSON API contract](http://127.0.0.1:8000/openapi.json). To use the editor token in Swagger, display it in your **local** terminal before starting the server (`$env:QUOTE_EDITOR_TOKEN` in PowerShell or `printf '%s\n' "$QUOTE_EDITOR_TOKEN"` in Bash). Click **Authorize** and paste the token value. The dashboard only needs public read access. Keep the token out of source files and screenshots.

### IP, port, hostname and FQDN

| Address | Meaning |
|---|---|
| `127.0.0.1` | IPv4 loopback. A server bound here accepts connections from the same host or VM. |
| `localhost` | A name usually resolving to a loopback address. Inside Multipass it points to the guest. |
| `0.0.0.0` | A server bind setting that listens on all IPv4 interfaces. Connect using an actual host IP or DNS name. |
| `8000` | Port number. It selects this listening service on the host. |
| `quotes.example.com` | Example fully qualified domain name (FQDN). DNS maps the name to an address. This lab does not register a domain. |

For a Multipass lab you can keep loopback and use `multipass exec stock-lab -- curl -fsS http://127.0.0.1:8000/api/quotes/HAL`. To access the Ubuntu server from a Windows browser over a trusted lab network, bind to `0.0.0.0` and use the VM IP from `multipass info stock-lab`, subject to routing and firewall rules. Use loopback for the token demo. A deployed multi-user service needs HTTPS, appropriate identity verification and per-user authorization.

## 3. Choose the method

| HTTP method and path | Meaning in this lab | Successful response |
|---|---|---|
| `GET /api/quotes` | Read a list. A GET requests no change to quote data. | 200 + JSON array |
| `GET /api/quotes/HAL` | Read one symbol. | 200 + JSON object |
| `POST /api/quotes` | Create one paper quote. POST more generally asks the resource to process submitted data. | 201 + object + Location header |
| `PUT /api/quotes/HAL` | Replace all editable fields of an existing quote. The symbol is its identity. | 200 + replaced object |
| `PATCH /api/quotes/HAL` | Change only its price. Exchange stays intact. | 200 + updated object |
| `DELETE /api/quotes/HAL` | Remove the tracked quote. | 204, empty body |

**Retries:** Repeating the same PUT leaves the same stored values. A second DELETE can return 404 because the resource is already gone; its intended final state is still the same. This API returns 409 if you repeat a create for an existing symbol. Its PATCH sets an absolute price. A PATCH that added ₹10 would behave differently on retry.

## 4. Where does request data go?

| Place | Question it answers | Stock-market example |
|---|---|---|
| Path parameter | Which individual resource? | `/api/quotes/HAL` binds `symbol="HAL"`. |
| Query parameters | Which subset, and how many? | `/api/quotes?exchange=NSE&limit=2` filters and limits the list. |
| Request body | What values should be created or changed? | `{"price_paise":425000}` is the PATCH JSON body. |
| Header | What metadata or credential accompanies this request? | `Content-Type: application/json`, `Authorization: Bearer …`, or `X-Request-ID: lesson-1`. |

For a paper order, the same convention would give `GET /api/orders/1001` to read order 1001 and `GET /api/orders?status=open` to filter a collection. These two paths are design examples. The runnable service implements quotes.

## 5. Try a complete quote lifecycle

In Swagger use **Try it out → Execute**. Start with a read, then edit HAL and watch the open dashboard. The last four rows use a separate BEL quote so the exercise leaves HAL visible.

| Step | Request | JSON body or observation |
|---|---|---|
| 1 | GET `/api/quotes/HAL` | Initially `{"price_paise":420000,"exchange":"NSE","symbol":"HAL"}`. One rupee is 100 paise. |
| 2 | PATCH `/api/quotes/HAL` | `{"price_paise":425000}` → dashboard displays ₹4,250.00. |
| 3 | POST `/api/quotes` | `{"symbol":"BEL","price_paise":30000,"exchange":"NSE"}` → 201. |
| 4 | PUT `/api/quotes/BEL` | `{"price_paise":31000,"exchange":"BSE"}` → the table and exchange-count chart update. |
| 5 | GET `/api/quotes?exchange=BSE&limit=10` | BEL and INFY now appear with the initial seed data. |
| 6 | DELETE `/api/quotes/BEL` | 204. A fresh GET for BEL returns 404. |

**Bash curl equivalents** (set the same editor token in the client terminal for writes):

```bash
base=http://127.0.0.1:8000
curl -i -H 'X-Request-ID: lesson-1' "$base/api/quotes/HAL"
curl -sS "$base/api/quotes?exchange=NSE&limit=2"
curl -i -X PATCH "$base/api/quotes/HAL" \
  -H "Authorization: Bearer $QUOTE_EDITOR_TOKEN" \
  -H 'Content-Type: application/json' -d '{"price_paise":425000}'
```

## 6. Read the code in request order

1. In `dashboard.html`, `refresh()` calls `fetch()`, reads JSON and updates the table. The pie shows the **count of displayed quotes per exchange**, not portfolio value. The browser refreshes every five seconds and whenever you change the filter. This is polling, so an edit may take up to one polling interval to appear.
2. In `app.py`, find `@app.get("/api/quotes/{symbol}")`. FastAPI takes the symbol from the path. A type annotation plus `Header()` reads the optional request ID. The handler selects one SQLite row and returns a JSON representation.
3. Follow `Depends(require_editor)` on a write route. It checks the bearer credential against a server-side environment variable. The demo recognizes one shared editor identity. A request ID is only a tracing label.
4. Pydantic models validate the request. Whole positive integer paise keep prices exact. PUT requires price and exchange. PATCH accepts only price; a supplied exchange is rejected.
5. Each request gets a database connection. SQL parameters keep values separate from SQL text. Writes commit as transactions. The dashboard reads the committed data on its next fetch. Set `MARKET_DB` to an alternate database path if needed.

## 7. Diagnose the response

| Status | Example | Check |
|---|---|---|
| 401 | Missing or incorrect editor credential | Swagger authorization or bearer header |
| 404 | Valid symbol with no stored row | Symbol and resource path |
| 405 | Method unsupported on this path | Method and collection/item route |
| 409 | Creating BEL twice | Existing symbol |
| 422 | Price is negative, symbol lowercase, or PUT omits exchange | Validation details in the response |
| 503 | Writes disabled because the server has no editor token | Server environment; restart after configuring it |

**Practice:** Change HAL's price with PATCH, restart the server, and confirm the new price persists. Then try the same one-field body with PUT and explain why the status changes.

**Run the tests:** In the activated virtual environment run `python -m unittest -v`. In Windows PowerShell without activation use `.\.venv\Scripts\python.exe -m unittest -v`. Tests use temporary SQLite files and cover filtering, headers, authorization, validation, CRUD, and restart persistence.

[FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/) · [FastAPI CLI](https://fastapi.tiangolo.com/fastapi-cli/) · [HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110) · [PATCH semantics](https://www.rfc-editor.org/rfc/rfc5789) · [uv environments](https://docs.astral.sh/uv/pip/environments/)

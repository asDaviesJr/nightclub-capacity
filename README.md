# Nightclub Capacity

A full-stack web app for counting how many people are inside each of several nightclubs. Door staff press **+** when someone enters and **-** when someone leaves. Each club row turns yellow when the count reaches the club's warning threshold and red when it reaches the maximum, and the **+** button disappears when the club is full. Clubs can be added, edited and deleted. The front end is React with reactstrap (Bootstrap), and the back end is a Flask REST API that keeps the clubs in a SQL database.

![Nightclub Capacity main page](docs/nightclub-capacity.png)

## Course context

Course project for SWEN-344 at the Rochester Institute of Technology (RIT). The course number comes from the database helper (`swen_344_db_utils.py`) and the database name (`swen344`) in the source. The term is not recorded in the source.

## What it does

- Lists every club with its name, city, music genre and current occupancy, sorted by ID.
- **+** and **-** buttons call the API to add or remove one person, then reload the page.
- Row colors: green below the threshold, yellow from the threshold up to the maximum, red at or above the maximum. **+** is hidden at the maximum and **-** is hidden at zero.
- **Add Club** opens a form for name, city, genre, maximum occupancy and yellow threshold. If no threshold reaches the server, it uses 80% of the maximum.
- **Edit** opens the same form filled in with the club's values. **Delete** removes the club.
- The database starts with four demo clubs: Club Arcane (max 100, yellow at 70), Club Underground (50, 30), Club Soda (20, 12) and Studio 52 (52, 32). The server drops and recreates the table each time it starts, so counts reset on restart.

### REST API

| Method and path | What it does |
| --- | --- |
| `GET /clubs` | List all clubs as JSON |
| `POST /clubs` | Add a club (JSON body: `name`, `city`, `genre`, `max_occ`, `thres_occ`) |
| `DELETE /clubs?id=<id>` | Delete a club |
| `PUT /clubs/<id>` | Update a club's name, city, genre, maximum and threshold |
| `PUT /adding/<id>` | Add one person to a club |
| `PUT /subtracting/<id>` | Remove one person from a club |

## How it works

```mermaid
flowchart LR
    U[Door staff in a browser] --> C["React client (client/)"]
    C -->|"fetch /clubs, /adding/id, /subtracting/id"| F["Flask and Flask-RESTful (server/server.py)"]
    F --> A["club_api.py resources"]
    A --> D["swen_344_db_utils.py"]
    D -->|"DB_HOST not set"| S[("SQLite demo file")]
    D -->|"DB_HOST set"| P[("PostgreSQL, as in the original")]
    F -->|"serves client/build when built"| U

    classDef client fill:#e1e5f2,stroke:#4a5a8c,color:#1f1f1f
    classDef server fill:#cfe8e6,stroke:#2b7a74,color:#1f1f1f
    classDef data fill:#fff2cc,stroke:#b38f00,color:#1f1f1f
    class U,C client
    class F,A,D server
    class S,P data
```

```mermaid
sequenceDiagram
    participant U as Door staff
    participant R as React ClubInfo row
    participant F as Flask API
    participant DB as Database
    U->>R: press + for Club Soda
    R->>F: PUT /adding/3
    F->>DB: SELECT occupancy, max_occ, thres_occ WHERE id = 3
    F->>DB: UPDATE clubs SET occupancy to the new count
    R->>R: reload page
    R->>F: GET /clubs
    F->>DB: SELECT all clubs
    F-->>R: JSON list of clubs
    R-->>U: row shows new count and color
```

## Screenshot

The screenshot above is from a local run with the SQLite demo data, after these API calls: 12 people added to Club Arcane, 35 to Club Underground and 20 to Club Soda. It shows the three row colors.

## Run locally

Needs Python 3.12 or later and Node.js 22.

### One process (built client served by Flask)

```bash
# Build the React client
cd client
npm ci
npm run build
cd ..

# Start the server; it creates server/club_demo.db with the demo clubs
cd server
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PORT=5050 python server.py
```

Open http://127.0.0.1:5050/.

### Development mode (two processes)

The React dev server proxies API calls to `http://localhost:5000`, as in the original `package.json`. On macOS, port 5000 may be taken by the AirPlay Receiver; turn it off or use the one-process setup above.

```bash
cd server && python server.py          # terminal 1, port 5000
cd client && npm start                 # terminal 2, port 3000
```

### Using PostgreSQL instead of SQLite

The original project used PostgreSQL. To use it, set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` and `DB_PASSWORD` (see `.env.example`) before starting the server. The server then runs `server/api/club_schema.sql`, the original schema, against that database. This mode was not tested in 2026.

### Tests

```bash
cd server && pip install -r requirements-dev.txt && python -m pytest -v
cd client && CI=true npm test -- --watchAll=false
```

## How CI works

`.github/workflows/ci.yml` runs on every push to `main`, on pull requests and on demand:

1. **Server**: installs the Python requirements on Python 3.12 and runs the pytest API tests in `server/tests/` against a temporary SQLite database.
2. **Client**: runs `npm ci`, the Jest tests and a production build on Node.js 22, with `CI=true` so build warnings fail the job.
3. **Demo**: builds the client, starts `server.py` with the SQLite demo data, adds visitors through the API (12, 35 and 20 people into the first three clubs), takes a Playwright (Chromium) screenshot of the main page and uploads it as the `nightclub-capacity-screenshot` artifact. The job summary shows the `GET /clubs` result as a table.
4. **Secret scan**: downloads gitleaks 8.30.1, checks its SHA-256 checksum and scans the full git history.

Every action is pinned to a commit SHA and the workflow token is read-only. Dependabot checks npm, pip and the pinned actions monthly.

## Changes in 2026

- The PostgreSQL host, database, user and password were in a committed `server/api/db.yml`. That file is removed. The settings now come from environment variables (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`).
- When `DB_HOST` is not set, the server uses a local SQLite file, so the demo runs without a database server. `server/api/club_schema_sqlite.sql` is a SQLite copy of the original schema with the same four demo clubs. PyYAML is no longer used (it only read `db.yml`), so its unused import in `club_api.py` is removed.
- `server.py` now serves the built React client from `client/build` at `/`, reads the port from `PORT` and only turns on Flask debug mode when `FLASK_DEBUG=1` (the original always ran with `debug=True`).
- `react-scripts` is updated from 4.0.3 to 5.0.1, because version 4 does not build on current Node.js. `package-lock.json` is regenerated. No other entries in `package.json` changed.
- The client test file was the Create React App placeholder, which looked for a "learn react" link and failed. It is replaced with tests that render the app with a mocked API and check the **+** and **-** button rules.
- Added `server/requirements.txt`, server API tests, the CI workflow, Dependabot config and `.env.example`. Removed an empty `server/__init__.py`.

### Left out of this repository

The original folder held several stages of the same assignment series plus unrelated material. Only the final full-stack version (`fullstack-react` and `server`) is kept here, with `fullstack-react` renamed to `client`. Left out:

- `public/`: the first plain HTML, CSS and JavaScript version ("Web Assignment 0").
- `asd1520-react/`: the first React version, with four fixed clubs and radio buttons. It also held a copy of the React tic-tac-toe tutorial, which is not part of this project.
- `club-react/`: a client-only React version that kept clubs in memory. Its city filter form was not connected to the list.
- A committed `node_modules` folder (about 1,260 files), a root `package.json` for it, compiled Python files and a GitLab CI file that published `asd1520-react` to GitLab Pages on Node 12.

## Limits

- No login. Anyone who can reach the server can change counts, edit clubs or delete them.
- SQL statements are built by joining strings with user input, so the API is open to SQL injection. This is the original code and is not fixed here.
- The server does not check limits. The UI hides **+** at the maximum and **-** at zero, but direct API calls can push the count above the maximum or below zero.
- The Add Club form sends the threshold as `hres_occ` (a typo), so the server never receives it and always uses 80% of the maximum for new clubs.
- After **Add Club**, the new club does not appear until the page is reloaded.
- Counts are reset to zero every time the server starts, because it reruns the schema file.
- The club list does not give React a `key` for each row, so React prints a warning in the browser console.
- The page title is still the Create React App default, "React App".

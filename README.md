# Evently — Event Ticket Booking System

A full-stack event discovery and ticket booking application built for the **Incubyte TDD Kata: Event Ticket Booking System** assessment. The backend uses Python + FastAPI, SQLAlchemy and SQLite. The frontend is a responsive React single-page application styled with Tailwind CSS and custom CSS.

## Features

### Customer
- Register and log in with password hashing and JWT bearer tokens.
- Browse upcoming events and search by event name, venue, category and ticket-price range. The API also supports date ranges.
- Book one or more tickets. Inventory is reduced only when a booking succeeds.
- View personal booking history and cancel a confirmed booking before the event starts.
- Cancellation restores the booked seats and cannot be repeated.

### Administrator
- Admin-only event creation, editing, deletion and seat additions.
- Event codes are unique (case-insensitive after normalization).
- Booking history prevents an event from being deleted; confirmed bookings also prevent its seat count from being reduced below already-booked inventory.
- The first admin account is created from environment variables on application startup.

### Engineering
- Persistent SQLite database using SQLAlchemy (not an in-memory application database).
- Pydantic request validation, clear HTTP errors, JWT authentication and role-based authorization.
- Atomic conditional inventory update to prevent overselling under concurrent booking requests.
- Automated backend tests using pytest and FastAPI TestClient.
- Interactive OpenAPI/Swagger documentation at `/docs`.

## Technology stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, FastAPI, Uvicorn |
| ORM / database | SQLAlchemy 2, SQLite |
| Authentication | JWT (python-jose), bcrypt password hashing |
| Validation | Pydantic v2 |
| Frontend | React 18, Vite, Tailwind CSS, custom responsive CSS |
| Tests | pytest, FastAPI TestClient, httpx |

## Project structure

```text
event-ticket-booking-system/
├── backend/
│   ├── app/
│   │   ├── routers/          # Authentication, events and booking routes
│   │   ├── database.py       # SQLAlchemy engine and session dependency
│   │   ├── dependencies.py   # JWT user and admin dependencies
│   │   ├── main.py           # FastAPI application and initial admin
│   │   ├── models.py         # User, Event and Booking database models
│   │   ├── schemas.py        # Pydantic request/response schemas
│   │   └── security.py       # Password hashing and JWT helpers
│   ├── tests/                # API/business-rule tests
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/App.jsx           # React SPA
│   ├── src/styles.css        # Responsive design
│   ├── .env.example
│   └── package.json
├── docs/
├── prompts/
└── README.md
```

## Requirements

Install these before running:
- Python 3.11 or newer
- Node.js 20 or newer (includes npm)
- Git (recommended for the assessment workflow)

## Run locally on Windows (PowerShell)

Open two terminals in VS Code. Do not run backend and frontend in the same terminal.

### 1. Backend setup

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, use Command Prompt and run:

```cmd
.venv\Scripts\activate.bat
```

For a local assessment run, the example admin is:
- Email: `admin@example.com`
- Password: `Admin@12345`

Change these values in `backend/.env` before sharing or deploying the application. Also replace `SECRET_KEY` with a long random secret. Never commit a real `.env` file.

Start the API:

```powershell
uvicorn app.main:app --reload
```

Backend URLs:
- API root: http://localhost:8000/
- Health check: http://localhost:8000/health
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

The SQLite database file (`event_booking.db`) is created in the backend working directory on first run.

### Log in and use Swagger (http://localhost:8000/docs)

1. Expand `POST /api/auth/login`, choose **Try it out**, enter your email and password, then **Execute**.
2. Copy the `access_token` value from the response (without the quotes).
3. Click **Authorize**, paste it into **Value** (do not type `Bearer`), click **Authorize**, then **Close**.
4. Call any locked endpoint. Swagger sends `Authorization: Bearer <token>` for you, and remembers it across reloads.

Tokens expire after 60 minutes by default. A `401` means log in again; a `403` means your role or ownership does not allow the action. Use **Authorize → Logout** before pasting another token. On a shared computer, always log out, because the token is stored in the browser.

### 2. Frontend setup

Open a second terminal:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open http://localhost:5173. The frontend calls the backend at `http://localhost:8000` by default. If you change the backend address, update `VITE_API_URL` in `frontend/.env` and restart Vite.

### 3. Try the application

1. Sign in as the example admin account.
2. Select **Add event** and create a future-dated event with an event code, venue, category, price and available seats.
3. Use a separate browser/incognito window to register a customer account.
4. Browse events and book tickets as the customer.
5. Open **My bookings** to review or cancel the booking.
6. Return to the admin session to edit an event, add seats or delete an event with no bookings.

New public registrations always receive the `customer` role. Do not expose the initial admin credentials in a deployed environment.

## API reference

All application routes are prefixed as shown below. Except registration and login, endpoints require `Authorization: Bearer <access_token>`.

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Create customer account |
| POST | `/api/auth/login` | Public | Get JWT access token |
| GET | `/api/events` | Authenticated | List upcoming events |
| GET | `/api/events/search` | Authenticated | Search by `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price` |
| POST | `/api/events` | Admin | Create event |
| PUT | `/api/events/{id}` | Admin | Update event |
| DELETE | `/api/events/{id}` | Admin | Delete event with no booking history |
| POST | `/api/events/{id}/add-seats` | Admin | Add seats using `{ "seats": 50 }` |
| POST | `/api/events/{id}/book` | Authenticated | Book using `{ "tickets": 2 }` |
| GET | `/api/bookings/me` | Authenticated | View own bookings |
| POST | `/api/bookings/{id}/cancel` | Booking owner | Cancel before event starts |

### Event example

```json
{
  "event_code": "EVT-PUNE-001",
  "name": "Indie Music Night",
  "venue": "Pune Arena",
  "category": "concert",
  "description": "An evening of live independent music.",
  "starts_at": "2027-02-20T18:30:00+05:30",
  "ticket_price": 799,
  "seats_available": 250
}
```

`category` must be `concert`, `conference`, `sports` or `theatre`. Send `starts_at` with a timezone; a value without one is treated as UTC.

### Booking example

Request: `POST /api/events/1/book`

```json
{ "tickets": 2 }
```

A successful booking stores the user, event, ticket quantity, total price at booking time, booking timestamp and `confirmed` status. The response includes the related event.

## Business rules implemented

- Event codes are unique; codes are normalized to uppercase before storage.
- Ticket quantity must be an integer of at least one and cannot exceed available inventory.
- A booking cannot be made after the event has started.
- Booking total is the event's current ticket price multiplied by the number of tickets; the stored total does not change if the event price is later edited.
- Only the booking owner can cancel, and only before the event starts.
- Cancellation changes status to `cancelled`, restores inventory and cannot be performed twice.
- An event with booking history cannot be deleted. An admin cannot set available seats below the number of confirmed tickets.
- Booking inventory reduction is an atomic database update with an availability condition to protect against overselling.

## Run tests and create a test report

From the `backend` folder with the virtual environment activated:

```powershell
pytest -v
pytest --cov=app --cov-report=term-missing
```

The included tests cover registration/login, duplicate email, admin-only event creation, unique event code, booking totals and inventory changes, invalid ticket quantities, cancellation and ownership authorization, and search filters.

Save your actual terminal output as `docs/test-report.txt` after running the tests. Do not claim a test passed unless you have run it in your environment. A starter report template is provided in `docs/TEST_REPORT_TEMPLATE.md`.

## Git workflow and AI co-authorship

The assessment asks you to start a fresh repository and commit frequently. Example workflow:

```bash
git init
git add .
git commit -m "chore: initialize event ticket booking project"
git add backend/app/schemas.py backend/app/routers/auth.py
git commit -m "feat: add registration and JWT login"
git add backend/tests
git commit -m "test: cover authentication and booking rules"
git add frontend README.md docs prompts
git commit -m "feat: build event booking user interface"
```

For every commit where an AI tool contributed, follow the assessment's required co-author trailer format. Use the actual tool identity/address supplied by the tool provider; do not invent an identity. Keep the blank lines before the trailer. Example format from the assessment:

```text
feat: implement event registration

Used ChatGPT to help draft the initial endpoint and test cases; reviewed and tested the changes.

Co-authored-by: AI Tool Name <AI@users.noreply.github.com>
```

Do not copy the example identity blindly; confirm the correct co-author format for the tool you used.

## My AI Usage

This project was prepared with assistance from **ChatGPT (OpenAI)** in this conversation. AI assistance was used to translate the assessment requirements into a project structure, draft backend models/schemas/routes, prepare frontend components and styling, and propose automated tests and documentation.

**Claude (Anthropic)** was then used to add JWT bearer authorization to Swagger UI, fix event timezone handling, restrict categories, load `.env`, and write the related tests and README notes, working test-first.

*Reflection (rewrite in your own words):* failing tests exposed gaps that reading the code alone could miss, such as tokens without an expiry being accepted. AI output still needs to be run and understood before submission.

The generated implementation must be reviewed and understood by the candidate. Run the application and tests locally, inspect the API behavior, fix any environment-specific issues, and be ready to explain the authentication flow, database relationships, inventory update, cancellation behavior and tests. Do not claim that AI-generated code was independently authored. Record any additional AI tools and the exact ways you used them here before submission.

## AI conversation history — assessment requirement

The assessment explicitly requires complete, unedited AI chat exports for every session in `prompts/`. This project folder contains a placeholder only. Export or copy the full original conversation from the AI tool you used into this folder exactly as provided by that tool (for example `.md`, `.json`, `.jsonl` or `.txt`). Do not replace the full history with this README or a summary. Redact credentials, personal information and local file paths if needed, as allowed by the assessment.

## Before submission checklist

- [ ] Run backend and frontend locally and verify all screens.
- [ ] Run `pytest -v` and save the real test output in `docs/test-report.txt`.
- [ ] Add screenshots of login, event listing, booking and admin UI to `docs/screenshots/` and embed them here.
- [ ] Add complete, unedited AI chat history to `prompts/`.
- [ ] Replace example admin password and development JWT secret.
- [ ] Review the code and be ready to explain it in your own words.
- [ ] Create a new GitHub repository for this assessment; do not reuse an earlier assessment repository.
- [ ] Add AI co-author trailers to applicable commits.

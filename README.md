# CampusConnect API

Flask API for browsing campus events and creating or viewing registrations. Data is stored in Supabase.

## Run locally

From the repository root:

```powershell
cd Backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` in `Backend/.env`, then run:

```powershell
python app.py
```

The API listens on `http://localhost:5000` by default. `PORT` can override the port.

## API routes

| Method | Path | Notes |
| --- | --- | --- |
| GET | `/api/events` | List events |
| GET | `/api/events/{id}` | Get one event |
| POST | `/api/registrations` | Create a registration; JSON body must include `event_id` and `user_id` |
| GET | `/api/me/registrations?user_id={id}` | List registrations for the supplied user ID |
| GET | `/api/events/{id}/registrations` | List registrations for an event |
| GET | `/health` | Service health check |

The event endpoints use the `events` table. Registration endpoints use the `registrations` table and expect `event_id` and `user_id` columns. The registration list is public because this API has no authentication or authorization.

## Deploy to Render

The repository includes a root-level `render.yaml` Blueprint. Create a Blueprint from the GitHub repository and provide `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` when prompted. Render installs the pinned dependencies and starts the Flask app with Gunicorn.

The Supabase project must allow the configured publishable key to perform the table operations used by the API. The app does not bypass Supabase database permissions.

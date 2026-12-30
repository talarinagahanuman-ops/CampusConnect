import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from postgrest import APIError
from supabase import Client, create_client


load_dotenv()

app = Flask(__name__)

supabase_url = os.environ.get("SUPABASE_URL")
supabase_key = os.environ.get("SUPABASE_PUBLISHABLE_KEY")
supabase: Client | None = (
    create_client(supabase_url, supabase_key)
    if supabase_url and supabase_key
    else None
)


@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.before_request
def handle_preflight():
    if request.method == "OPTIONS":
        return "", 204
    return None


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


def database_client():
    if supabase is None:
        return None, (jsonify({"error": "Supabase is not configured"}), 503)
    return supabase, None


def database_error(error):
    code = getattr(error, "code", None)
    status = 409 if code == "23505" else 400 if code else 500
    return jsonify({"error": getattr(error, "message", str(error))}), status


@app.route("/api/events")
def list_events():
    client, error_response = database_client()
    if error_response:
        return error_response

    try:
        result = client.table("events").select("*").execute()
        return jsonify(result.data), 200
    except APIError as error:
        return database_error(error)


@app.get("/api/events/<event_id>")
def get_event(event_id):
    client, error_response = database_client()
    if error_response:
        return error_response

    try:
        result = (
            client.table("events")
            .select("*")
            .eq("id", event_id)
            .limit(1)
            .execute()
        )
        if not result.data:
            return jsonify({"error": "Event not found"}), 404
        return jsonify(result.data[0]), 200
    except APIError as error:
        return database_error(error)


@app.post("/api/registrations")
def create_registration():
    client, error_response = database_client()
    if error_response:
        return error_response

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400
    if not payload.get("event_id") or not payload.get("user_id"):
        return jsonify({"error": "event_id and user_id are required"}), 400

    try:
        result = client.table("registrations").insert(payload).execute()
        registration = result.data[0] if result.data else payload
        return jsonify(registration), 201
    except APIError as error:
        return database_error(error)


@app.get("/api/me/registrations")
def get_user_registrations():
    client, error_response = database_client()
    if error_response:
        return error_response

    user_id = request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "user_id query parameter is required"}), 400

    try:
        result = (
            client.table("registrations")
            .select("*")
            .eq("user_id", user_id)
            .execute()
        )
        return jsonify(result.data), 200
    except APIError as error:
        return database_error(error)


@app.get("/api/events/<event_id>/registrations")
def get_event_registrations(event_id):
    client, error_response = database_client()
    if error_response:
        return error_response

    try:
        result = (
            client.table("registrations")
            .select("*")
            .eq("event_id", event_id)
            .execute()
        )
        return jsonify(result.data), 200
    except APIError as error:
        return database_error(error)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))

"""Mock HR/IT Helpdesk API for a watsonx Assistant project.

Endpoints
---------
GET  /health
GET  /leave/balance?employee_id=E101
POST /tickets                {"employee_id", "category", "description"}
GET  /tickets/<ticket_id>
POST /password-reset         {"employee_id"}

Data is in-memory, so it resets whenever the server restarts.
"""
import os
from datetime import datetime, timezone
from functools import wraps

from flask import Flask, jsonify, request

app = Flask(__name__)

# Optional simple API key (set HELPDESK_API_KEY to enable).
API_KEY = os.environ.get("HELPDESK_API_KEY")

VALID_CATEGORIES = {"hr", "it", "payroll", "facilities"}

EMPLOYEES = {
    "E101": {"name": "Asha Rao", "leave_balance": {"casual": 6, "sick": 8, "earned": 12}},
    "E102": {"name": "Ravi Kumar", "leave_balance": {"casual": 2, "sick": 5, "earned": 9}},
    "E103": {"name": "Meera Nair", "leave_balance": {"casual": 0, "sick": 3, "earned": 15}},
}

TICKETS = {}
_ticket_counter = 1000


def require_api_key(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if API_KEY and request.headers.get("X-API-Key") != API_KEY:
            return error("Invalid or missing API key.", 401)
        return fn(*args, **kwargs)
    return wrapper


def error(message, status):
    return jsonify({"error": message}), status


def get_employee(employee_id):
    if not employee_id:
        return None, error("employee_id is required.", 400)
    employee = EMPLOYEES.get(employee_id.strip().upper())
    if not employee:
        return None, error(f"Employee '{employee_id}' not found.", 404)
    return employee, None

@app.get("/")
def home():
    return jsonify({
        "service": "HR/IT Helpdesk API",
        "endpoints": ["/health", "/leave/balance", "/tickets", "/password-reset"],
    })

@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/leave/balance")
@require_api_key
def leave_balance():
    employee_id = request.args.get("employee_id", "")
    employee, err = get_employee(employee_id)
    if err:
        return err
    balance = employee["leave_balance"]
    return jsonify({
        "employee_id": employee_id.strip().upper(),
        "name": employee["name"],
        "leave_balance": balance,
        "total_days": sum(balance.values()),
    })


@app.post("/tickets")
@require_api_key
def create_ticket():
    global _ticket_counter
    data = request.get_json(silent=True) or {}
    employee, err = get_employee(data.get("employee_id", ""))
    if err:
        return err

    category = str(data.get("category", "")).strip().lower()
    description = str(data.get("description", "")).strip()
    if category not in VALID_CATEGORIES:
        return error(f"category must be one of: {', '.join(sorted(VALID_CATEGORIES))}.", 400)
    if len(description) < 5:
        return error("description must be at least 5 characters.", 400)

    _ticket_counter += 1
    ticket_id = f"TKT-{_ticket_counter}"
    TICKETS[ticket_id] = {
        "ticket_id": ticket_id,
        "employee_id": data["employee_id"].strip().upper(),
        "category": category,
        "description": description,
        "status": "Open",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return jsonify(TICKETS[ticket_id]), 201


@app.get("/tickets/<ticket_id>")
@require_api_key
def get_ticket(ticket_id):
    ticket = TICKETS.get(ticket_id.strip().upper())
    if not ticket:
        return error(f"Ticket '{ticket_id}' not found.", 404)
    return jsonify(ticket)


@app.post("/password-reset")
@require_api_key
def password_reset():
    data = request.get_json(silent=True) or {}
    employee, err = get_employee(data.get("employee_id", ""))
    if err:
        return err
    return jsonify({
        "employee_id": data["employee_id"].strip().upper(),
        "message": f"A password reset link has been sent to the registered email of {employee['name']}. "
                   "The link expires in 30 minutes.",
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)

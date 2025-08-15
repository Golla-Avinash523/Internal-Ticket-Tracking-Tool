# main.py
from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import RedirectResponse, StreamingResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import Session
import csv, io
from datetime import datetime, date, timedelta

from database import engine, Base, get_db
from models import Ticket

app = FastAPI()
# small demo secret — replace in production
app.add_middleware(SessionMiddleware, secret_key="!change_me_demo_secret!")

# static & templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# create tables (models must be imported above)
Base.metadata.create_all(bind=engine)


# ----- Helpers -----
def require_login(request: Request):
    if not request.session.get("user"):
        return RedirectResponse("/login")


# ----- Home -----
@app.get("/", response_class=HTMLResponse)
def home():
    return RedirectResponse(url="/tickets")


# ----- AUTH -----
@app.get("/login")
def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.post("/login")
def login_post(request: Request, username: str = Form(...), password: str = Form(...)):
    # demo credentials: admin / password123
    if username == "admin" and password == "password123":
        request.session["user"] = username
        return RedirectResponse("/tickets", status_code=302)
    return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"}, status_code=401)

@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login")


# ----- TICKETS CRUD -----
@app.get("/tickets")
def list_tickets(request: Request, db: Session = Depends(get_db)):
    if not request.session.get("user"):
        return RedirectResponse("/login")
    tickets = db.query(Ticket).order_by(Ticket.created_at.desc()).all()
    return templates.TemplateResponse("tickets.html", {"request": request, "tickets": tickets, "user": request.session.get("user")})

@app.get("/tickets/new")
def new_ticket_get(request: Request):
    if not request.session.get("user"):
        return RedirectResponse("/login")
    return templates.TemplateResponse("ticket_form.html", {"request": request, "action": "Create", "ticket": None})

@app.post("/tickets/new")
def new_ticket_post(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    priority: str = Form("Normal"),
    assignee: str = Form(""),
    db: Session = Depends(get_db),
):
    if not request.session.get("user"):
        return RedirectResponse("/login")
    t = Ticket(
        title=title,
        description=description,
        priority=priority,
        assignee=assignee,
        status="Open",
    )
    db.add(t)
    db.commit()
    return RedirectResponse("/tickets", status_code=302)

@app.get("/tickets/{ticket_id}/edit")
def edit_ticket_get(request: Request, ticket_id: int, db: Session = Depends(get_db)):
    if not request.session.get("user"):
        return RedirectResponse("/login")
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        return RedirectResponse("/tickets")
    return templates.TemplateResponse("ticket_form.html", {"request": request, "action": "Edit", "ticket": ticket})

@app.post("/tickets/{ticket_id}/edit")
def edit_ticket_post(
    request: Request,
    ticket_id: int,
    title: str = Form(...),
    description: str = Form(""),
    status: str = Form("Open"),
    priority: str = Form("Normal"),
    assignee: str = Form(""),
    db: Session = Depends(get_db),
):
    if not request.session.get("user"):
        return RedirectResponse("/login")
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if ticket:
        ticket.title = title
        ticket.description = description
        ticket.status = status
        ticket.priority = priority
        ticket.assignee = assignee
        ticket.updated_at = datetime.utcnow()
        db.commit()
    return RedirectResponse("/tickets", status_code=302)

@app.post("/tickets/{ticket_id}/delete")
def delete_ticket(request: Request, ticket_id: int, db: Session = Depends(get_db)):
    if not request.session.get("user"):
        return RedirectResponse("/login")
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if ticket:
        db.delete(ticket)
        db.commit()
    return RedirectResponse("/tickets", status_code=302)


# ----- EXPORT CSV -----
@app.get("/export")
def export_csv(request: Request, range: str = "daily", db: Session = Depends(get_db)):
    if not request.session.get("user"):
        return RedirectResponse("/login")
    now = datetime.utcnow()
    if range == "daily":
        start = datetime.combine(date.today(), datetime.min.time())
    elif range == "weekly":
        start = now - timedelta(days=7)
    elif range == "monthly":
        start = now - timedelta(days=30)
    else:
        # custom ISO range e.g. 2023-01-01T00:00:00,2023-01-31T23:59:59
        try:
            parts = range.split(",")
            start = datetime.fromisoformat(parts[0])
            # optional end is parts[1]
        except Exception:
            start = datetime.combine(date.today(), datetime.min.time())

    tickets = db.query(Ticket).filter(Ticket.created_at >= start).order_by(Ticket.created_at.desc()).all()

    csv_file = io.StringIO()
    writer = csv.writer(csv_file)
    writer.writerow(["id", "title", "description", "status", "priority", "assignee", "created_at", "updated_at"])
    for t in tickets:
        writer.writerow([t.id, t.title, t.description or "", t.status, t.priority, t.assignee or "", t.created_at.isoformat(), t.updated_at.isoformat() if t.updated_at else ""])
    csv_bytes = csv_file.getvalue().encode("utf-8")
    headers = {"Content-Disposition": f"attachment; filename=tickets_{range}.csv"}
    return StreamingResponse(io.BytesIO(csv_bytes), media_type="text/csv", headers=headers)

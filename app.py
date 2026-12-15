"""Vercel Flask entry point for the ViVu website."""

import logging
import os
from urllib.parse import quote

from flask import Flask, Response, redirect, request

from backend import server
from backend.postgres_store import PostgresStore


on_vercel = os.environ.get("VERCEL") == "1"
static_folder = None if on_vercel else str(server.ROOT / "public")
app = Flask(__name__, static_folder=static_folder, static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 20_000
database_url = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
store = PostgresStore(
    database_url,
    admin_email=os.environ.get("VIVU_ADMIN_EMAIL", "").strip().lower(),
    admin_password=os.environ.get("VIVU_ADMIN_PASSWORD", ""),
) if database_url else None


@app.after_request
def add_security_headers(response):
    if not on_vercel:
        for name, value in server.SECURITY_HEADERS:
            response.headers[name] = value
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
def home():
    if on_vercel:
        return redirect("/index.html", code=302)
    return app.send_static_file("index.html")


@app.route("/api/<path:route>", methods=["GET", "POST", "PATCH"])
def api(route):
    if store is None:
        return {"error": "Cơ sở dữ liệu ViVu chưa được kết nối."}, 503
    try:
        store.prepare()
    except Exception as error:
        logging.error("ViVu database preparation failed (%s)", type(error).__name__)
        return {"error": "Cơ sở dữ liệu ViVu đang bận hoặc chưa sẵn sàng."}, 503

    target = "/api/" + quote(route, safe="/")
    if request.query_string:
        target += "?" + request.query_string.decode("ascii", errors="replace")
    booking = server.BookingAPI(
        request.headers, request.stream, hosted=True, connect_db=store.connect
    )
    status, body = booking.dispatch(request.method, target)
    return Response(body, status=status, content_type="application/json; charset=utf-8")

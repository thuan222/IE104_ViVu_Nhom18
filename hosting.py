"""Run the ViVu booking API and public assets with a WSGI server."""

import os
from datetime import datetime
from http import HTTPStatus
from pathlib import Path
from threading import Lock
from urllib.parse import quote

from whitenoise import WhiteNoise

import server


def database_path():
    mount = os.environ.get("RAILWAY_VOLUME_MOUNT_PATH")
    if mount:
        directory = Path(mount)
        if not directory.is_absolute() or not directory.is_dir():
            raise RuntimeError("The Railway volume must be mounted before starting ViVu.")
        return directory / "vivu.db"
    if os.environ.get("RAILWAY_ENVIRONMENT_ID"):
        raise RuntimeError("Attach a persistent volume to the ViVu service.")
    database = os.environ.get("VIVU_DB")
    if not database or not Path(database).is_absolute():
        raise RuntimeError("Set VIVU_DB to an absolute path on persistent storage.")
    return Path(database)


def create_application():
    server.DB = database_path()
    schedule_day = datetime.now().date()
    server.init(
        hosted=True,
        admin_email=os.environ.get("VIVU_ADMIN_EMAIL", "").strip().lower(),
        admin_password=os.environ.get("VIVU_ADMIN_PASSWORD", ""),
    )
    schedule_lock = Lock()

    def api(environ, start_response):
        nonlocal schedule_day
        path = environ["PATH_INFO"]
        if not path.startswith("/api/"):
            start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
            return [b"Not found"]

        if path in ("/api/meta", "/api/trips"):
            today = datetime.now().date()
            if today != schedule_day:
                with schedule_lock:
                    if today != schedule_day:
                        with server.connect() as connection:
                            connection.execute("BEGIN IMMEDIATE")
                            server.seed_schedule(connection, today)
                        schedule_day = today

        target = quote(path, safe="/")
        if environ.get("QUERY_STRING"):
            target += "?" + environ["QUERY_STRING"]
        request_headers = {
            "Authorization": environ.get("HTTP_AUTHORIZATION", ""),
            "Content-Length": environ.get("CONTENT_LENGTH") or "0",
        }
        status, body = server.BookingAPI(
            request_headers, environ["wsgi.input"], hosted=True
        ).dispatch(environ["REQUEST_METHOD"], target)
        start_response(f"{status} {HTTPStatus(status).phrase}", [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Cache-Control", "no-store"),
            ("Content-Length", str(len(body))),
        ])
        return [body]

    app = WhiteNoise(api, root=str(server.ROOT / "public"), index_file=True)

    def application(environ, start_response):
        def secure_response(status, headers, exc_info=None):
            return start_response(status, [*headers, *server.SECURITY_HEADERS], exc_info)

        return app(environ, secure_response)

    return application


if __name__ == "__main__":
    from waitress import serve

    serve(
        create_application(),
        host=os.environ.get("VIVU_HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "8000")),
        threads=4,
        connection_limit=100,
        channel_timeout=30,
        max_request_body_size=20_000,
    )

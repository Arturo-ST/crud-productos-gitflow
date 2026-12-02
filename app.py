
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from http.cookies import SimpleCookie
from urllib.parse import urlsplit
from contextlib import contextmanager
import json
import mimetypes
import sqlite3
import secrets
import hmac

ROOT = Path(__file__).parent
DB_PATH = ROOT / "productos.db"

# Credenciales de demostración para pruebas académicas
VALID_USER = "admin"
VALID_PASSWORD = "Admin123*"

# Sesiones activas
SESSIONS = set()


@contextmanager
def connection():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row

    try:
        with db:
            yield db
    finally:
        db.close()


def initialize():
    with connection() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT NOT NULL DEFAULT '',
            precio REAL NOT NULL CHECK(precio >= 0),
            cantidad INTEGER NOT NULL CHECK(cantidad >= 0)
        )""")


def respond(handler, code, value, headers=None):
    payload = json.dumps(
        value, ensure_ascii=False
    ).encode("utf-8")

    handler.send_response(code)
    handler.send_header(
        "Content-Type", "application/json; charset=utf-8"
    )
    handler.send_header("Content-Length", str(len(payload)))

    if headers:
        for key, val in headers.items():
            handler.send_header(key, val)

    handler.end_headers()
    handler.wfile.write(payload)


def read_json(handler):
    size = int(handler.headers.get("Content-Length", "0"))

    if size > 65536:
        raise ValueError("Solicitud demasiado grande")

    if size <= 0:
        raise ValueError("Debe enviar un JSON")

    try:
        value = json.loads(handler.rfile.read(size))
    except (ValueError, UnicodeDecodeError):
        raise ValueError("JSON inválido")

    if not isinstance(value, dict):
        raise ValueError("Se espera un objeto JSON")

    return value


def dispatch(method, path, data=None):
    from features import create, read, update, delete

    if path == "/api/productos" and method == "POST":
        return create.handle(data)

    if path == "/api/productos" and method == "GET":
        return read.handle()

    if path.startswith("/api/productos/"):
        try:
            item_id = int(path.rsplit("/", 1)[-1])
        except ValueError:
            return 400, {"error": "ID inválido"}

        if item_id < 1:
            return 400, {"error": "ID inválido"}

        if method == "PUT":
            return update.handle(item_id, data)

        if method == "DELETE":
            return delete.handle(item_id)

    return 404, {"error": "Ruta no encontrada"}


class Handler(BaseHTTPRequestHandler):

    def session_token(self):
        cookies = SimpleCookie()

        try:
            cookies.load(self.headers.get("Cookie", ""))
        except Exception:
            return None

        session = cookies.get("session")
        return session.value if session else None

    def authenticated(self):
        return self.session_token() in SESSIONS

    def redirect(self, location):
        self.send_response(302)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def login(self):
        try:
            data = read_json(self)
        except ValueError as exc:
            return respond(self, 400, {"error": str(exc)})

        username = data.get("username", "")
        password = data.get("password", "")

        if not isinstance(username, str) or not isinstance(password, str):
            return respond(self, 400, {
                "error": "Credenciales inválidas"
            })

        if not username or not password:
            return respond(self, 400, {
                "error": "Todos los campos son obligatorios"
            })

        if len(username) > 50 or len(password) > 64:
            return respond(self, 400, {
                "error": "Longitud máxima excedida"
            })

        valid_user = hmac.compare_digest(
            username.encode("utf-8"),
            VALID_USER.encode("utf-8")
        )

        valid_password = hmac.compare_digest(
            password.encode("utf-8"),
            VALID_PASSWORD.encode("utf-8")
        )

        if not (valid_user and valid_password):
            return respond(self, 401, {
                "error": "Usuario o contraseña incorrectos"
            })

        SESSIONS.discard(self.session_token())

        token = secrets.token_urlsafe(32)
        SESSIONS.add(token)

        return respond(
            self,
            200,
            {"message": "Inicio de sesión exitoso"},
            {
                "Set-Cookie":
                    f"session={token}; Path=/; HttpOnly; SameSite=Strict"
            }
        )

    def logout(self):
        SESSIONS.discard(self.session_token())

        return respond(
            self,
            200,
            {"message": "Sesión cerrada"},
            {
                "Set-Cookie":
                    "session=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict"
            }
        )

    def api(self, method):
        path = urlsplit(self.path).path

        if path == "/api/login" and method == "POST":
            return self.login()

        if path == "/api/logout" and method == "POST":
            return self.logout()

        if not self.authenticated():
            return respond(self, 401, {
                "error": "Debe iniciar sesión"
            })

        try:
            data = read_json(self) if method in ("POST", "PUT") else None
            code, body = dispatch(method, path, data)

        except ValueError as exc:
            code, body = 400, {"error": str(exc)}

        except sqlite3.Error:
            code, body = 500, {"error": "Error de base de datos"}

        respond(self, code, body)

    def do_GET(self):
        path = urlsplit(self.path).path

        if path.startswith("/api/"):
            return self.api("GET")

        if path == "/":
            path = "/index.html"

        if path == "/index.html" and not self.authenticated():
            return self.redirect("/login.html")

        if path == "/login.html" and self.authenticated():
            return self.redirect("/")

        permitted = {
            "/index.html",
            "/login.html",
            "/login.js",
            "/style.css",
            "/script.js"
        }

        if path not in permitted:
            return respond(self, 404, {
                "error": "Archivo no encontrado"
            })

        target = ROOT / "static" / path.lstrip("/")

        if not target.is_file():
            return respond(self, 404, {
                "error": "Interfaz aún no disponible"
            })

        raw = target.read_bytes()

        self.send_response(200)
        self.send_header(
            "Content-Type",
            mimetypes.guess_type(target.name)[0] or "text/plain"
        )
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        self.api("POST")

    def do_PUT(self):
        self.api("PUT")

    def do_DELETE(self):
        self.api("DELETE")


if __name__ == "__main__":
    initialize()
    print("CRUD disponible en http://localhost:8000")

    ThreadingHTTPServer(
        ("127.0.0.1", 8000), Handler
    ).serve_forever()

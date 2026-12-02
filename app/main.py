import os
import time
from datetime import datetime
from pathlib import Path

# 1. .env dosyasını diğer modüller (controllers / provider) yüklenmeden ÖNCE oku
_env_path = Path(__file__).resolve().parent.parent / ".env"
if _env_path.exists():
    for _line in _env_path.read_text(encoding="utf-8").splitlines():
        _clean = _line.strip()
        if _clean and not _clean.startswith("#") and "=" in _clean:
            _k, _v = _clean.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip())

from fastapi import FastAPI, Request, HTTPException
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import JSONResponse, HTMLResponse, RedirectResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.controllers import router
from app.database import engine, Base
from app.models import *
from app.auth import SESSION_COOKIE_NAME, parse_session_token

# Tabloların veritabanında var olduğundan emin ol
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Zeynep Altun - Alumni Tracking MVC API",
    version="4.0.0",
    docs_url=None,
    redoc_url=None,
)

# --- 1. Logger Middleware ---
os.makedirs("logs", exist_ok=True)


@app.middleware("http")
async def logger_middleware(request: Request, call_next):
    start_time = time.time()
    try:
        response = await call_next(request)
        duration_ms = round((time.time() - start_time) * 1000)
        current_time = datetime.now().strftime("%H:%M:%S")

        log_line = f"{current_time} {request.method} {request.url.path} {response.status_code} {duration_ms}ms\n"
        print(log_line.strip())

        return response
    except Exception as exc:
        duration_ms = round((time.time() - start_time) * 1000)
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        error_line = f"[{current_time}] ERROR {request.method} {request.url.path} - {str(exc)}\n"

        with open("logs/error.logs", "a", encoding="utf-8") as f:
            f.write(error_line)
        raise exc


# --- 2. Auth Middleware ---
PUBLIC_PATHS = {
    "/",
    "/hello",
    "/about",
    "/web/login",
    "/web/register",
    "/web/logout",
    "/api/auth/login",
    "/api/auth/logout",
    "/api/auth/register",
    "/docs",
    "/openapi.json",
    "/redoc",
    "/api/swagger",
}

PUBLIC_PREFIXES = (
    "/hello/",
    "/sum/",
    "/static/",
)


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        token = request.cookies.get(SESSION_COOKIE_NAME)
        if not token:
            auth_header = request.headers.get("Authorization", "")
            if auth_header.startswith("Bearer "):
                token = auth_header.removeprefix("Bearer ").strip()

        request.state.user = parse_session_token(token)

        path = request.url.path
        is_public = path in PUBLIC_PATHS or any(path.startswith(prefix) for prefix in PUBLIC_PREFIXES)

        if not is_public and request.state.user is None:
            if path.startswith("/api/"):
                return JSONResponse(
                    status_code=401,
                    content={
                        "error": "Unauthorized",
                        "message": "Giriş yapmanız gerekiyor.",
                        "path": str(request.url),
                    },
                )
            return RedirectResponse(url="/web/login", status_code=303)

        response = await call_next(request)
        return response


app.add_middleware(AuthMiddleware)

# --- 3. 404 Guardian ---
@app.exception_handler(404)
async def custom_404_handler(request: Request, exc: HTTPException):
    html_content = """
    <!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <title>Sayfa Bulunamadı - 404</title>
        <style>
            body { font-family: Arial, sans-serif; background-color: #f4f7f6; text-align: center; padding-top: 100px; color: #333; }
            h1 { font-size: 72px; color: #e74c3c; margin-bottom: 10px; }
            p { font-size: 18px; color: #666; }
            a { display: inline-block; margin-top: 20px; padding: 10px 20px; background-color: #3498db; color: white; text-decoration: none; border-radius: 5px; }
            a:hover { background-color: #2980b9; }
        </style>
    </head>
    <body>
        <h1>404</h1>
        <p>Aradığınız sayfa veya kaynak bulunamadı.</p>
        <a href="/api/swagger">API Dokümantasyonuna Dön</a>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content, status_code=404)


# --- 4. 5xx Guardian ---
@app.exception_handler(Exception)
async def custom_5xx_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "Sunucu tarafında beklenmeyen bir hata oluştu. Lütfen daha sonra tekrar deneyin.",
            "path": str(request.url),
        },
    )


# --- 5. Swagger UI ---
@app.get("/api/swagger", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title=app.title,
        swagger_js_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js",
        swagger_css_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css",
    )


# --- 6. Router ---
app.include_router(router)
# app/middleware/trace_middleware.py

from starlette.middleware.base import BaseHTTPMiddleware
from app.logger import set_trace_id

class TraceIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        set_trace_id()  # Gán trace_id mới cho mỗi request
        response = await call_next(request)
        return response

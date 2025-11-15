# middleware.py
import time
import logging
from fastapi import FastAPI, Request

# ---------------------------
# Logger setup
# ---------------------------
logger = logging.getLogger("app_logger")
logger.setLevel(logging.INFO)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(message)s"
)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

# ---------------------------
# Middleware registration
# ---------------------------
def register_logger(app: FastAPI):

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        client = request.client.host if request.client else "unknown"
        msg = f"{client} - {request.method} {request.url.path} - {response.status_code} in {process_time:.3f}s"
        logger.info(msg)
        return response

import logging
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.routers import auth_router, chat_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("coffee_support")

app = FastAPI(title="Чат-бот поддержки кофейни (CoffeeSupport)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"Запрос: {request.method} {request.url.path}")
    try:
        response = await call_next(request)
        duration = round((time.time() - start_time) * 1000, 2)
        logger.info(f"Ответ: {response.status_code} ({duration} мс)")
        return response
    except Exception as e:
        logger.error(f"Ошибка сервера: {e}")
        return JSONResponse(
            status_code=500, content={"detail": "Внутренняя ошибка сервера"}
        )


app.include_router(auth_router.router)
app.include_router(chat_router.router)

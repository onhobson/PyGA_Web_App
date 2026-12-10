from app.core.exception_handlers import invalid_address_handler, invalid_address_group_handler, service_error_handler
from app.core.exceptions import InvalidAddressError, InvalidAddressErrorGroup, ServiceError
from app.services.optimization import JobManager
from app.routes import routers

from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import uvicorn


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create global JobManager to be injected
    manager = JobManager()
    app.state.job_manager = manager

    # Load .env file to process
    env_path = Path(__file__).resolve().parent.parent / ".env"
    load_dotenv(dotenv_path=env_path)

    yield


app = FastAPI(lifespan=lifespan)


origins = [
    "http://localhost:5173",  # Vite default dev port
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in routers:
    app.include_router(router)


for exception, handler in [
    (InvalidAddressError, invalid_address_handler),
    (InvalidAddressErrorGroup, invalid_address_group_handler),
    (ServiceError, service_error_handler),
]:
    app.add_exception_handler(exception, handler)


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


if __name__ == "__main__":
    uvicorn.run("app.main:app", reload=True)

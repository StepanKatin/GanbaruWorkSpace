from fastapi import FastAPI, Depends, APIRouter, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from api.routes.auth import auth_router
from api.routes.users import users_router
from api.routes.internal import internal_router
from api.routes.telemetry import telemetry_router
from contextlib import asynccontextmanager
from core.redis import init_redis, close_redis, get_redis
from core.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_redis()
    yield
    await close_redis()


app = FastAPI(version= "0.1.0", description="Ganbaru Group cooperate work platform",
              lifespan=lifespan)

_cors_origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
if _cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(internal_router)
app.include_router(telemetry_router)


@app.get("/")
async def root()->dict:
    #Retutn Static Html For LogIn
    return {"message": "It is ROOT Endpoint"}

@app.get("/panel")
async def get_pannel():
    pass

@app.get("/health")
async def health():
    try:
        await get_redis().ping()
        return {"status": "ok", "redis": "ok"}
    except Exception:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, 
                            detail={"status": "degraded", "redis": "down"})
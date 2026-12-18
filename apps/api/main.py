"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from dotenv import load_dotenv

from settings.settings import API_ROOT

# Settings read .env themselves, but third-party libraries (LangChain's Gemini
# client, in particular) read os.environ directly, so the file must also be
# loaded into the process environment. Absolute path keeps it cwd-independent.
load_dotenv(API_ROOT / ".env")

from fastapi import FastAPI  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402

from db.database import check_database_connection, engine  # noqa: E402
from router import api_router  # noqa: E402


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Fail fast and loudly if Postgres is unreachable, rather than letting the
    # first request explode with an asyncpg traceback.
    await check_database_connection()
    try:
        yield
    finally:
        await engine.dispose()


app = FastAPI(title="Audio Book API", lifespan=lifespan)

# allow_credentials=True forbids a wildcard origin (browsers reject the
# combination), so the local web app is listed explicitly.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health Check"])
def health_check():
    return {"Hello": "World"}


app.include_router(api_router)

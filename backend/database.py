from sqlalchemy import create_engine
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv

load_dotenv()

# Render entrega DATABASE_URL. Se conserva DB_* para desarrollo local.
database_url = os.getenv("DATABASE_URL", "").strip()

if database_url:
    # Compatibilidad con URLs postgres:// antiguas de algunos proveedores.
    if database_url.startswith("postgres://"):
        database_url = "postgresql+psycopg2://" + database_url[len("postgres://"):]
    elif database_url.startswith("postgresql://"):
        database_url = "postgresql+psycopg2://" + database_url[len("postgresql://"):]
    parsed_url = make_url(database_url)
    if parsed_url.drivername not in {"postgresql+psycopg2", "postgresql"}:
        raise RuntimeError("DATABASE_URL debe apuntar a PostgreSQL")
    DATABASE_URL = parsed_url.set(drivername="postgresql+psycopg2")
else:
    if os.getenv("ODONTO_ENV", "development").strip().lower() == "production":
        required_settings = ("DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME")
        if any(not os.getenv(name) for name in required_settings):
            raise RuntimeError("En producción configura DATABASE_URL o todas las variables DB_USER, DB_PASSWORD, DB_HOST, DB_PORT y DB_NAME")

    DATABASE_URL = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "1234"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "BASE_DE_DATOS_FINAL"),
    )

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=2,
    max_overflow=0,
    pool_recycle=300,
    echo=False,
    hide_parameters=True,
    connect_args={"connect_timeout": 10},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

from fastapi import FastAPI, APIRouter, Request, status
from fastapi.responses import JSONResponse
from routes.auth_routes import router as Auth_Router
from routes.tenant_routes import router as Tenant_Router
from models.user_model import User
from sqlmodel import SQLModel
from core.database import engine
from sqlalchemy.exc import OperationalError, IntegrityError
from core.exceptions import AppException
import psycopg2

app = FastAPI()

app.include_router(Auth_Router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(Tenant_Router, prefix="/api/v1/tenants", tags=["tenants"])

# SQLModel.metadata.drop_all(engine)
SQLModel.metadata.create_all(engine)


@app.get("/")
def health_check():
    return {"status": "success", "message": "sever running"}


# Sqlalchemy operation error
@app.exception_handler(OperationalError)
async def handle_operational_error(request: Request, exc: OperationalError):
    return JSONResponse(
        status_code=500, content={"message": "Database connection error"}
    )


@app.exception_handler(IntegrityError)
def handle_unique_constraint_error(request: Request, exc: IntegrityError):
    if isinstance(exc.orig, psycopg2.errors.UniqueViolation):

        constraint_name = exc.orig.diag.constraint_name or ""
        parts = constraint_name.split("_")
        field_name = parts[1] if len(parts) > 1 else constraint_name
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": f"{field_name} already exists"},
        )
    elif isinstance(exc.orig, psycopg2.errors.NotNullViolation):
        constraint_name = exc.orig.diag.column_name or ""
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": f"{constraint_name} required"},
        )

    print(exc.orig)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"message": "Database integrity error"},
    )


@app.exception_handler(AppException)
def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(status_code=exc.status_code, content={"message": exc.message})

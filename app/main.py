from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.database import Base, engine
from app.api.routes import auth, users, excel
from app.models import user, excel_file
from app.core.security import hash_password
from app.core.database import SessionLocal
from app.models.user import User
import os

# Crear tablas
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ExLapp API", version="1.0.0")

# CORS — permite Angular en desarrollo
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Archivos estáticos (avatares)
os.makedirs("uploads/avatars", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Routers
app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(excel.router, prefix="/api")

# Crear admin por defecto al iniciar
@app.on_event("startup")
def create_default_admin():
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == "admin@exlapp.com").first():
            admin = User(
                nombre="Admin",
                apellidos="ExLapp",
                email="admin@exlapp.com",
                hashed_password=hash_password("admin123"),
                role="admin",
                is_active=True
            )
            db.add(admin)
            db.commit()
            print("✅ Admin por defecto creado")
    finally:
        db.close()

@app.get("/")
def root():
    return {"message": "ExLapp API funcionando"}
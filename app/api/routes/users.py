from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import decode_token, hash_password
from app.models.user import User
from app.schemas.user import UserOut, UserUpdate
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import shutil, os, uuid

router = APIRouter(prefix="/users", tags=["users"])
bearer = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db)
) -> User:
    payload = decode_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Token inválido")
    user = db.query(User).filter(User.id == int(payload["sub"])).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return user

def require_admin(current: User = Depends(get_current_user)) -> User:
    if current.role != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado")
    return current

@router.get("/me", response_model=UserOut)
def get_me(current: User = Depends(get_current_user)):
    return current

@router.put("/me", response_model=UserOut)
def update_me(data: UserUpdate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.nombre:     current.nombre    = data.nombre
    if data.apellidos:  current.apellidos = data.apellidos
    if data.email:      current.email     = data.email
    if data.password:   current.hashed_password = hash_password(data.password)
    db.commit()
    db.refresh(current)
    return current

@router.post("/me/avatar", response_model=UserOut)
def upload_avatar(
    file: UploadFile = File(...),
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    os.makedirs("uploads/avatars", exist_ok=True)
    ext = file.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    path = f"uploads/avatars/{filename}"
    with open(path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    current.avatar_url = f"/uploads/avatars/{filename}"
    db.commit()
    db.refresh(current)
    return current

# ── Admin endpoints ──
@router.get("/", response_model=List[UserOut])
def list_users(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    return db.query(User).all()

@router.put("/{user_id}/toggle", response_model=UserOut)
def toggle_user(user_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return user

@router.delete("/{user_id}")
def delete_user(user_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    db.delete(user)
    db.commit()
    return {"message": "Usuario eliminado"}

@router.put("/{user_id}/role")
async def change_role(user_id: int, body: dict, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    if current_user.email != "admin@exlapp.com":
        raise HTTPException(status_code=403, detail="Solo el super admin puede cambiar roles")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if user.email == "admin@exlapp.com":
        raise HTTPException(status_code=403, detail="No puedes modificar al super admin")
    user.role = body.get("role", user.role)
    db.commit()
    return {"ok": True}
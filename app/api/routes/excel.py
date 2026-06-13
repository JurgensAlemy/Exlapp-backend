from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.excel_file import ExcelFile
from app.schemas.excel_file import ExcelFileCreate, ExcelFileUpdate, ExcelFileOut
from app.api.routes.users import get_current_user
from app.models.user import User

router = APIRouter(prefix="/excels", tags=["excels"])

@router.get("/", response_model=List[ExcelFileOut])
def list_excels(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(ExcelFile).filter(ExcelFile.owner_id == current.id).all()

@router.post("/", response_model=ExcelFileOut, status_code=201)
def create_excel(data: ExcelFileCreate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    file = ExcelFile(name=data.name, content=data.content, owner_id=current.id)
    db.add(file)
    db.commit()
    db.refresh(file)
    return file

@router.get("/{file_id}", response_model=ExcelFileOut)
def get_excel(file_id: int, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    file = db.query(ExcelFile).filter(ExcelFile.id == file_id, ExcelFile.owner_id == current.id).first()
    if not file:
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    return file

@router.put("/{file_id}", response_model=ExcelFileOut)
def update_excel(file_id: int, data: ExcelFileUpdate, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    file = db.query(ExcelFile).filter(ExcelFile.id == file_id, ExcelFile.owner_id == current.id).first()
    if not file:
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    if data.name:    file.name    = data.name
    if data.content: file.content = data.content
    db.commit()
    db.refresh(file)
    return file

@router.delete("/{file_id}")
def delete_excel(file_id: int, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    file = db.query(ExcelFile).filter(ExcelFile.id == file_id, ExcelFile.owner_id == current.id).first()
    if not file:
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    db.delete(file)
    db.commit()
    return {"message": "Archivo eliminado"}

@router.get("/admin/all", response_model=List[ExcelFileOut])
def list_all_excels(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current.role != "admin":
        raise HTTPException(status_code=403, detail="Acceso denegado")
    return db.query(ExcelFile).all()
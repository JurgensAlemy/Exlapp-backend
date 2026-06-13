from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

class ExcelFileCreate(BaseModel):
    name: str
    content: Optional[Any] = None

class ExcelFileUpdate(BaseModel):
    name: Optional[str] = None
    content: Optional[Any] = None

class ExcelFileOut(BaseModel):
    id: int
    name: str
    owner_id: int
    content: Optional[Any] = None  
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
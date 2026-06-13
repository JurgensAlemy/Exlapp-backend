from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class ExcelFile(Base):
    __tablename__ = "excel_files"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String, nullable=False)
    content    = Column(JSON, nullable=True)
    owner_id   = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    owner = relationship("User", backref="excel_files")
"""Database config API routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.database_config import (
    DatabaseConfigCreate,
    DatabaseConfigUpdate,
    DatabaseConfigResponse,
    ConnectionTestResult,
)
from app.services import database_config_service

router = APIRouter()


@router.get("", response_model=list[DatabaseConfigResponse])
async def list_database_configs(db: Session = Depends(get_db)):
    return database_config_service.list_database_configs(db)


@router.post("", response_model=DatabaseConfigResponse)
async def create_database_config(data: DatabaseConfigCreate, db: Session = Depends(get_db)):
    return database_config_service.create_database_config(db, data)


@router.get("/{config_id}", response_model=DatabaseConfigResponse)
async def get_database_config(config_id: int, db: Session = Depends(get_db)):
    config = database_config_service.get_database_config(db, config_id)
    if not config:
        raise HTTPException(status_code=404, detail="Database config not found")
    return config


@router.put("/{config_id}", response_model=DatabaseConfigResponse)
async def update_database_config(config_id: int, data: DatabaseConfigUpdate, db: Session = Depends(get_db)):
    config = database_config_service.update_database_config(db, config_id, data)
    if not config:
        raise HTTPException(status_code=404, detail="Database config not found")
    return config


@router.delete("/{config_id}")
async def delete_database_config(config_id: int, db: Session = Depends(get_db)):
    success = database_config_service.delete_database_config(db, config_id)
    if not success:
        raise HTTPException(status_code=404, detail="Database config not found")
    return {"ok": True}


@router.post("/{config_id}/test", response_model=ConnectionTestResult)
async def test_database_connection(config_id: int, db: Session = Depends(get_db)):
    result = database_config_service.test_connection(db, config_id)
    return result

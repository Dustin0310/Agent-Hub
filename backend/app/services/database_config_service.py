from sqlalchemy.orm import Session
from app.models.database_config import DatabaseConfig
from app.schemas.database_config import DatabaseConfigCreate, DatabaseConfigUpdate
from app.services.api_key_service import encrypt_key, decrypt_key


def list_database_configs(db: Session) -> list[DatabaseConfig]:
    return db.query(DatabaseConfig).order_by(DatabaseConfig.created_at.desc()).all()


def get_database_config(db: Session, config_id: int) -> DatabaseConfig | None:
    return db.query(DatabaseConfig).filter(DatabaseConfig.id == config_id).first()


def get_database_configs_by_ids(db: Session, ids: list[int]) -> list[DatabaseConfig]:
    if not ids:
        return []
    return db.query(DatabaseConfig).filter(DatabaseConfig.id.in_(ids), DatabaseConfig.is_active == True).all()


def create_database_config(db: Session, data: DatabaseConfigCreate) -> DatabaseConfig:
    encrypted_pw = encrypt_key(data.password) if data.password else None
    config = DatabaseConfig(
        name=data.name,
        description=data.description,
        db_type=data.db_type,
        host=data.host,
        port=data.port,
        database_name=data.database_name,
        username=data.username,
        encrypted_password=encrypted_pw,
    )
    db.add(config)
    db.commit()
    db.refresh(config)
    return config


def update_database_config(db: Session, config_id: int, data: DatabaseConfigUpdate) -> DatabaseConfig | None:
    config = db.query(DatabaseConfig).filter(DatabaseConfig.id == config_id).first()
    if not config:
        return None

    update_fields = ["name", "description", "db_type", "host", "port", "database_name", "username", "is_active"]
    for field in update_fields:
        value = getattr(data, field, None)
        if value is not None:
            setattr(config, field, value)

    # Handle password separately (encrypt before saving)
    if data.password is not None:
        config.encrypted_password = encrypt_key(data.password)

    db.commit()
    db.refresh(config)
    return config


def delete_database_config(db: Session, config_id: int) -> bool:
    config = db.query(DatabaseConfig).filter(DatabaseConfig.id == config_id).first()
    if not config:
        return False
    db.delete(config)
    db.commit()
    return True


def test_connection(db: Session, config_id: int) -> dict:
    """Test database connection by attempting to connect."""
    config = get_database_config(db, config_id)
    if not config:
        return {"success": False, "message": "Database config not found"}

    password = decrypt_key(config.encrypted_password) if config.encrypted_password else None

    try:
        if config.db_type == "mysql":
            import pymysql
            conn = pymysql.connect(
                host=config.host or "localhost",
                port=config.port or 3306,
                user=config.username,
                password=password or "",
                database=config.database_name,
                connect_timeout=10,
            )
            conn.close()
        elif config.db_type == "postgresql":
            import psycopg2
            conn = psycopg2.connect(
                host=config.host or "localhost",
                port=config.port or 5432,
                user=config.username,
                password=password or "",
                dbname=config.database_name,
                connect_timeout=10,
            )
            conn.close()
        elif config.db_type == "sqlite":
            import sqlite3
            conn = sqlite3.connect(config.database_name)
            conn.close()
        else:
            return {"success": False, "message": f"Unsupported db_type: {config.db_type}"}

        return {
            "success": True,
            "message": f"Successfully connected to {config.db_type} database '{config.database_name}'",
            "db_type": config.db_type,
            "database_name": config.database_name,
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Connection failed: {str(e)}",
            "db_type": config.db_type,
            "database_name": config.database_name,
        }


def get_connection_info(db: Session, config_id: int) -> dict | None:
    """Get decrypted connection info for a database config (used by tools)."""
    config = get_database_config(db, config_id)
    if not config or not config.is_active:
        return None

    password = decrypt_key(config.encrypted_password) if config.encrypted_password else None

    return {
        "db_type": config.db_type,
        "host": config.host,
        "port": config.port,
        "database_name": config.database_name,
        "username": config.username,
        "password": password,
    }

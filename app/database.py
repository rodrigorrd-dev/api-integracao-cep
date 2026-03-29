import pymysql
from flask_sqlalchemy import SQLAlchemy

from config import Config


db = SQLAlchemy()


def ensure_database_exists() -> None:
    connection = pymysql.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.Cursor,
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DATABASE}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        connection.commit()
    finally:
        connection.close()


def ensure_cliente_schema() -> None:
    connection = pymysql.connect(
        host=Config.MYSQL_HOST,
        port=Config.MYSQL_PORT,
        user=Config.MYSQL_USER,
        password=Config.MYSQL_PASSWORD,
        database=Config.MYSQL_DATABASE,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.Cursor,
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute("SHOW TABLES LIKE 'clientes'")
            if not cursor.fetchone():
                return

            cursor.execute(
                """
                SELECT COLUMN_NAME
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'clientes'
                """,
                (Config.MYSQL_DATABASE,),
            )
            existing_columns = {row[0] for row in cursor.fetchall()}

            statements = []
            if "cep_consultado_em" not in existing_columns:
                statements.append(
                    "ALTER TABLE clientes ADD COLUMN cep_consultado_em DATETIME NOT NULL "
                    "DEFAULT CURRENT_TIMESTAMP"
                )
            if "created_at" not in existing_columns:
                statements.append(
                    "ALTER TABLE clientes ADD COLUMN created_at DATETIME NOT NULL "
                    "DEFAULT CURRENT_TIMESTAMP"
                )
            if "updated_at" not in existing_columns:
                statements.append(
                    "ALTER TABLE clientes ADD COLUMN updated_at DATETIME NOT NULL "
                    "DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"
                )

            for statement in statements:
                cursor.execute(statement)

        connection.commit()
    finally:
        connection.close()

import os


class Config:
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3307"))
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "shadows2511")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "ecommerce_clientes")

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
        f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    VIA_CEP_URL = os.getenv("VIA_CEP_URL", "https://viacep.com.br/ws")
    VIA_CEP_TIMEOUT = int(os.getenv("VIA_CEP_TIMEOUT", "5"))

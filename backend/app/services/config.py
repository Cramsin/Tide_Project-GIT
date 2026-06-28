import os


class Settings:
    MOXA_HOST = os.environ.get("MOXA_HOST", "192.168.50.11")
    MOXA_PORT = int(os.environ.get("MOXA_PORT", "4001"))

    DB_HOST = os.environ.get("DB_HOST", "ais_database")
    DB_PORT = int(os.environ.get("DB_PORT", "5432"))
    DB_NAME = os.environ.get("DB_NAME", "ais")
    DB_USER = os.environ.get("DB_USER", "ais_user")
    DB_PASS = os.environ.get("DB_PASS", "ais_password")


settings = Settings()

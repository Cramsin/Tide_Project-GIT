import logging
import time

import psycopg2

from .config import settings
from .dispatcher import dispatch_message
from .stream import AISStream

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)


def get_db_connection():
    log.info("Connecting to database at %s:%s", settings.DB_HOST, settings.DB_PORT)
    conn = psycopg2.connect(
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        dbname=settings.DB_NAME,
        user=settings.DB_USER,
        password=settings.DB_PASS,
    )
    log.info("Database connection established.")
    return conn


def process_messages(db_conn):
    unhandled_counts = {}

    with AISStream(settings.MOXA_HOST, settings.MOXA_PORT) as connection:
        for msg in connection:
            try:
                decoded = msg.decode()
                msg_type = decoded.msg_type

                handler = dispatch_message(db_conn.cursor(), decoded)
                if not handler:
                    unhandled_counts[msg_type] = unhandled_counts.get(msg_type, 0) + 1
                    if unhandled_counts[msg_type] % 100 == 1:
                        log.debug(
                            "Unhandled msg_type=%s (seen %sx) — add to MSG_HANDLERS to process",
                            msg_type,
                            unhandled_counts[msg_type],
                        )
                db_conn.commit()
            except Exception as exc:
                log.error("Error processing message: %s", exc)
                db_conn.rollback()


if __name__ == "__main__":
    while True:
        try:
            conn = get_db_connection()
            process_messages(conn)
        except Exception as exc:
            log.error("Fatal error: %s", exc)
            time.sleep(5)

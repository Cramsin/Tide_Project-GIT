import logging

from pyais.stream import TCPConnection

log = logging.getLogger(__name__)


class AISStream:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.connection = None

    def __enter__(self):
        log.info("Connecting to AIS stream at %s:%s", self.host, self.port)
        self.connection = TCPConnection(self.host, self.port)
        self.connection.__enter__()
        return self.connection

    def __exit__(self, exc_type, exc, tb):
        if self.connection is not None:
            self.connection.__exit__(exc_type, exc, tb)
        return False

import logging

from .handlers import handle_aton, handle_methydro, handle_position, handle_static

log = logging.getLogger(__name__)

MSG_HANDLERS = {
    1: handle_position,
    2: handle_position,
    3: handle_position,
    18: handle_position,
    19: handle_position,
    5: handle_static,
    24: handle_static,
    21: handle_aton,
    8: handle_methydro,
}


def dispatch_message(cursor, decoded):
    msg_type = decoded.msg_type
    handler = MSG_HANDLERS.get(msg_type)
    if handler:
        data = decoded.asdict()
        handler(cursor, data)
        return True

    log.debug("Unhandled AIS message type %s", msg_type)
    return False

# BR-65: room state machine. RESERVED must be unassigned before maintenance.
ALLOWED = {
    "AVAILABLE": {"RESERVED", "OCCUPIED", "OUT_OF_SERVICE"},
    "RESERVED": {"AVAILABLE", "OCCUPIED"},
    "OCCUPIED": {"CLEANING"},
    "CLEANING": {"AVAILABLE", "OUT_OF_SERVICE"},
    "OUT_OF_SERVICE": {"AVAILABLE"},
}


class IllegalStateTransition(Exception):
    pass


def can_transition(src, dst):
    return dst in ALLOWED.get(src, set())


def transition(src, dst):
    if not can_transition(src, dst):
        raise IllegalStateTransition(f"{src} -> {dst}")
    return dst

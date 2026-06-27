import threading

_thread_locals = threading.local()


def set_current_db_alias(alias):
    _thread_locals.db_alias = alias


def get_current_db_alias():
    return getattr(_thread_locals, 'db_alias', 'default')


def clear_current_db_alias():
    if hasattr(_thread_locals, 'db_alias'):
        del _thread_locals.db_alias

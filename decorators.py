import time
from functools import wraps

def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            res = func(*args, **kwargs)
        except Exception as exc:
            exc.execution_time = time.perf_counter() - start
            raise
        end = time.perf_counter()
        return (res,end-start)
    return wrapper
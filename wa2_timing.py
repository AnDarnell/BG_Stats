import functools
import time


def timing(fn=None, *, label=None):
    def decorate(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            t0 = time.perf_counter()
            result = None
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                ms = (time.perf_counter() - t0) * 1000
                try:
                    n = len(result)
                except Exception:
                    n = "?"
                name = label or func.__name__
                details = "" if label else f"{args or ''}{kwargs or ''}"
                print(f"TIMING {name}{details}: {ms:.0f} ms, {n} rader", flush=True)
        return wrapper

    return decorate(fn) if fn is not None else decorate

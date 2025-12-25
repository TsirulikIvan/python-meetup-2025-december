import typing

try:
    import pyroscope
except ModuleNotFoundError:
    pyroscope = None


F = typing.TypeVar("F", bound=typing.Callable[..., typing.Any])


def trace(name: str) -> typing.Callable[[F], F]:
    def decorator(func: F) -> F:
        if pyroscope is None:
            return func
        tag_wrapper = getattr(pyroscope, "tag_wrapper", None)
        if tag_wrapper is None:
            return func
        return tag_wrapper({"span": name})(func)

    return decorator

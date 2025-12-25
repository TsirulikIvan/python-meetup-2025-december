import dataclasses
from http import HTTPStatus
import typing
import litestar
import advanced_alchemy

from litestar import exceptions as litestar_exceptions


@dataclasses.dataclass
class BaseApplicationError(Exception):
    def convert_to_http(self) -> tuple[HTTPStatus, str]:
        raise NotImplementedError  # pragma: no cover


def handle_application_error_in_litestar(
    _request: litestar.Request[typing.Any, typing.Any, typing.Any],
    exception: BaseApplicationError,
) -> litestar.Response[typing.Any]:
    status_code, error_message = exception.convert_to_http()
    raise litestar_exceptions.HTTPException(
        detail=error_message, status_code=status_code
    )


def handle_not_found_error(
    _request: litestar.Request[typing.Any, typing.Any, typing.Any],
    exception: advanced_alchemy.exceptions.NotFoundError,
) -> litestar.Response[typing.Any]:
    raise litestar_exceptions.NotFoundException(detail=exception.detail)

from contextlib import asynccontextmanager

import typing

from litestar.config.cors import CORSConfig
from litestar import Litestar
from microbootstrap import SwaggerConfig
from loguru import logger
import sys
from microbootstrap.bootstrappers.litestar import LitestarBootstrapper, LitestarConfig
from that_depends.providers import DIContextMiddleware

from python_meetup_application_profiling.external.pyroscope import trace
from python_meetup_application_profiling.api.rest import REST_ROUTER
from python_meetup_application_profiling.api.rpc import RPC_ROUTER
from python_meetup_application_profiling.ioc import IOCContainer
from python_meetup_application_profiling.settings import settings
from python_meetup_application_profiling.errors import BaseApplicationError, handle_application_error_in_litestar, handle_not_found_error
import advanced_alchemy

def _create_di_context_middleware(app: "ASGIApp") -> "ASGIApp":
    return typing.cast("ASGIApp", DIContextMiddleware(app, IOCContainer))

@asynccontextmanager
@trace("app.lifespan")
async def di_lifespan(app: Litestar) -> typing.AsyncIterator[None]:
    try:
        logger.remove()
        logger.add(sys.stdout, serialize=True, level="INFO")
        yield
    finally:
        engine = await IOCContainer.engine()
        await engine.dispose()
        await IOCContainer.tear_down()


def build_app() -> Litestar:
    return (
        LitestarBootstrapper(settings)
        .configure_application(
            LitestarConfig(
                route_handlers=[RPC_ROUTER, REST_ROUTER],
                exception_handlers={
                    BaseApplicationError: handle_application_error_in_litestar,
                    advanced_alchemy.exceptions.NotFoundError: handle_not_found_error,
                },
                lifespan=[di_lifespan],
                cors_config=CORSConfig(
                    allow_origins=["*"],
                    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
                    allow_headers=["*"],
                    max_age=600,
                )
            ),
        )
        .configure_instrument(SwaggerConfig())
        .bootstrap()
    )

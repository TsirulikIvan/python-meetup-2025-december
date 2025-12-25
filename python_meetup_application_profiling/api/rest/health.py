from litestar import get

from litestar.di import Provide
from python_meetup_application_profiling.ioc import IOCContainer
from python_meetup_application_profiling.external.pyroscope import trace
from python_meetup_application_profiling.services.health_service import HealthService


@get("/health", dependencies={"service": Provide(IOCContainer.health_service)})
async def health(service: HealthService) -> dict[str, str]:
    return await service.check()

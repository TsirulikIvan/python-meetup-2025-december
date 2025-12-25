from litestar import get

from litestar.di import Provide
from python_meetup_application_profiling.ioc import IOCContainer
from python_meetup_application_profiling.external.pyroscope import trace
from python_meetup_application_profiling.services.profiling_service import ProfilingService
import pyroscope


@get("/demo/async", dependencies={"service": Provide(IOCContainer.profiling_service)})
async def async_demo(
    service: ProfilingService,
    tasks: int = 5,
    delay_ms: int = 200,
) -> dict[str, object]:
    return await service.run_async(tasks, delay_ms)

@get("/demo/blocked_async", dependencies={"service": Provide(IOCContainer.profiling_service)})
async def blocked_demo(service: ProfilingService) -> dict[str, object]:
    return await service.blocked_task()

@get("/demo/async_with_pyroscope", dependencies={"service": Provide(IOCContainer.profiling_service)})
async def async_demo(
    service: ProfilingService,
    tasks: int = 5,
    delay_ms: int = 200,
) -> dict[str, object]:
    return await service.run_async(tasks, delay_ms)



@get("/demo/cpu", dependencies={"service": Provide(IOCContainer.profiling_service)})
async def cpu_demo(
    service: ProfilingService,
    limit: int = 5000,
    repeats: int = 1,
    threaded: bool = False,
) -> dict[str, object]:
    return await service.run_cpu(limit, repeats, threaded)


@get("/demo/mixed", dependencies={"service": Provide(IOCContainer.profiling_service)})
async def mixed_demo(
    service: ProfilingService,
    tasks: int = 5,
    delay_ms: int = 200,
    limit: int = 5000,
    repeats: int = 1,
) -> dict[str, object]:
    return await service.run_mixed(tasks, delay_ms, limit, repeats)

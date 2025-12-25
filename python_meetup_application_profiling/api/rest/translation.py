import typing

from litestar import get, post

from litestar.di import Provide
from python_meetup_application_profiling.ioc import IOCContainer
from python_meetup_application_profiling.external.pyroscope import trace
from python_meetup_application_profiling.services.translation_service import TranslationService, TranslationPayload


@post("/demo/translate", dependencies={'service': Provide(IOCContainer.translation_service)})
async def translate_payload(
    service: TranslationService,
    data: TranslationPayload,
) -> dict[str, typing.Any]:
    return await service.translate(data)


@get("/demo/translate/sample", dependencies={'service': Provide(IOCContainer.translation_service)})
async def translate_sample(service: TranslationService) -> dict[str, typing.Any]:
    return await service.sample_payload()

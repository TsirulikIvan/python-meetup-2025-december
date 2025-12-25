from litestar import Router

from python_meetup_application_profiling.api.rest.health import health
from python_meetup_application_profiling.api.rest.profiling import async_demo, cpu_demo, mixed_demo, blocked_demo
from python_meetup_application_profiling.api.rest.translation import translate_payload, translate_sample


REST_ROUTER = Router(
    path="/rest",
    route_handlers=[health, async_demo, cpu_demo, mixed_demo, translate_payload, translate_sample, blocked_demo],
)

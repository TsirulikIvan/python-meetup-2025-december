from python_meetup_application_profiling.external.pyroscope import trace
import dataclasses

@dataclasses.dataclass(slots=True, frozen=True, kw_only=True)
class HealthService:
    @trace("service.health.check")
    async def check(self) -> dict[str, str]:
        return {"status": "ok"}

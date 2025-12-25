import asyncio
import time

from python_meetup_application_profiling.external.pyroscope import trace
import dataclasses

@dataclasses.dataclass(slots=True, frozen=True, kw_only=True)
class ProfilingService:
    @trace("service.profiling.run_async")
    async def run_async(self, tasks: int, delay_ms: int) -> dict[str, object]:
        delay_seconds = delay_ms / 1000
        start = time.perf_counter()
        results = await asyncio.gather(
            *[self._sleep(delay_seconds, index) for index in range(tasks)],
        )
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return {
            "kind": "async",
            "tasks": tasks,
            "delay_ms": delay_ms,
            "elapsed_ms": elapsed_ms,
            "results": results,
        }

    @trace("service.profiling.run_cpu")
    async def run_cpu(self, limit: int, repeats: int, threaded: bool) -> dict[str, object]:
        start = time.perf_counter()
        if threaded:
            result = await asyncio.to_thread(self._cpu_work, limit, repeats)
        else:
            result = self._cpu_work(limit, repeats)
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return {
            "kind": "cpu",
            "limit": limit,
            "repeats": repeats,
            "threaded": threaded,
            "elapsed_ms": elapsed_ms,
            "result": result,
        }

    @trace("service.profiling.run_mixed")
    async def run_mixed(
        self,
        tasks: int,
        delay_ms: int,
        limit: int,
        repeats: int,
    ) -> dict[str, object]:
        start = time.perf_counter()
        async_result, cpu_result = await asyncio.gather(
            self.run_async(tasks, delay_ms),
            self.run_cpu(limit, repeats, True),
        )
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return {
            "kind": "mixed",
            "elapsed_ms": elapsed_ms,
            "async": async_result,
            "cpu": cpu_result,
        }

    @trace("service.profiling.sleep")
    async def _sleep(self, delay_seconds: float, index: int) -> dict[str, int]:
        await asyncio.sleep(delay_seconds)
        return {"task": index, "slept_ms": int(delay_seconds * 1000)}

    def _cpu_work(self, limit: int, repeats: int) -> dict[str, int]:
        total = 0
        last_prime = 2
        for _ in range(repeats):
            count, last_prime = self._count_primes(limit)
            total += count
        return {"count_total": total, "last_prime": last_prime}

    def _count_primes(self, limit: int) -> tuple[int, int]:
        count = 0
        last_prime = 2
        for number in range(2, limit + 1):
            if self._is_prime(number):
                count += 1
                last_prime = number
        return count, last_prime

    def _is_prime(self, number: int) -> bool:
        if number < 2:
            return False
        if number % 2 == 0:
            return number == 2
        divisor = 3
        while divisor * divisor <= number:
            if number % divisor == 0:
                return False
            divisor += 2
        return True

    async def _summ(self):
        return sum(i*i for i in range(1, 10_000_000))

    async def blocked_task(self):
        await asyncio.sleep(10)
        await asyncio.sleep(10)
        await self._summ()
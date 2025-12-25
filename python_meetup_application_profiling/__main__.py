import asyncio

from microbootstrap.granian_server import create_granian_server

from pyinstrument import Profiler
import aiomonitor
from python_meetup_application_profiling.settings import settings


def run_server() -> None:
    profiler = Profiler(async_mode="enabled")
    profiler.start()
    create_granian_server(
        "python_meetup_application_profiling.application:build_app",
        factory=True,
        workers_kill_timeout=2,
        settings=settings,
    ).serve()
    profiler.stop()
    with open("py-insrument-profile.html", "w") as html_report:
        html_report.write(profiler.output_html())


if __name__ == "__main__":
    run_server()

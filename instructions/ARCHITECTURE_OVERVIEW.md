# ARCHITECTURE_OVERVIEW.md

## Назначение

Этот документ задаёт **общую архитектуру Python-сервисов**.

Он определяет:
- структуру проекта
- принципы разделения ответственности
- правила запуска приложения
- целевую платформу (Kubernetes)

При конфликте с другими файлами — **приоритет у этого документа**.

---

## Базовые принципы

- SOLID (особенно SRP и DIP)
- Thin API / thin consumers
- Бизнес-логика живёт только в services
- Явные зависимости через конструкторы
- async-first
- Минимум магии, максимум явности

---

## Структура проекта (poetry / uv layout)

Проект **НЕ использует `src/`**.  
Корневая пакет-папка совпадает с именем сервиса.

```text
project_root/
├── pyproject.toml
├── README.md
├── settings.py
│
├── project_name/
│   ├── __init__.py
│   ├── __main__.py
│   ├── application.py
│   ├── ioc.py
│   │
│   ├── settings/
│   ├── api/
|       ├── rest/
|       ├── rpc/
│   ├── services/
│   ├── database/
│   ├── consumers/
│   └── external/
│
├── charts/
│   └── project-name/
│
└── tests/

```

# Базовые python-зависимости

## Основные

1. litestar
2. microbootstrap
3. granian
4. sqlalchemy
5. advanced-alchemy
6. pydantic
7. alembic
8. that-depends

## Dev

1. ruff
2. mypy
3. pytest
4. pytest-x-dist

### ruff rules
Configure at pyproject.toml

```
[tool.ruff]
fix = true
exclude = ["alembic"]
unsafe-fixes = true
line-length = 120

[tool.ruff.format]
docstring-code-format = true

[tool.ruff.lint]
select = ["ALL"]
ignore = ["EM", "FBT", "TRY003", "D1", "D203", "D213", "G004", "FA", "ANN101", "ANN102", "COM812", "ISC001", "RUF001",
"ARG001", "ANN201", "BLE001", "S104", "INP001"]

[tool.ruff.lint.isort]
no-lines-before = ["standard-library", "local-folder"]
known-third-party = []
known-local-folder = []
lines-after-imports = 2

```

---

# Entrypoint: `__main__.py`

## Назначение
- Единая точка запуска сервиса 
- Используется командой `python -m project_name `
- Не содержит логики конфигурации приложения

## Требования
- Функция `run_server() -> None`
- Запуск через `microbootstrap.granian_server.create_granian_server`
- ASGI приложение подключается как factory
- `settings` передаются в сервер

## Канонический шаблон
```python
from microbootstrap.granian_server import create_granian_server

from project_name.settings import settings


def run_server() -> None:
    create_granian_server(
        "project_name.application:build_app",
        factory=True,
        workers_kill_timeout=2,
        settings=settings,
    ).serve()


if __name__ == "__main__":
    run_server()

```

# Composition root: `application.py`
## Назначение
`application.py` — единственное место, где:
- собирается Litestar
- подключаются роутеры
- конфигурируется DI middleware
- описывается lifespan
- настраиваются exception handlers
- подключается observability

## Сборка приложения
Приложение создаётся через `LitestarBootstrapper`

```python
from microbootstrap.bootstrappers.litestar import LitestarBootstrapper, LitestarConfig
from that_depends.providers import DIContextMiddleware

def build_app() -> Litestar:
    return (
        LitestarBootstrapper(settings)
        .configure_application(
            LitestarConfig(
                route_handlers=[rpc_router, REST_ROUTER],
                exception_handlers={...},
                lifespan=[...],
                cors_config=...,
            )
        )
        .configure_instrument(microbootstrap.SwaggerConfig())
        .bootstrap()
    )

```

## Dependency Injection
- Используется that-depends
- Контейнер объявлен в ioc.py
- Контейнер — single source of truth для зависимостей
- DI контекст подключается middleware’ом

```python
DIContextMiddleware(app, IOCContainer)
```

## Lifespan
В lifespan:
- настраивается логирование
- освобождаются ресурсы
- teardown DI контейнера
```python
@asynccontextmanager
async def di_lifespan(app: Litestar):
    try:
        logger.add(sys.stdout, serialize=True)
        yield
    finally:
        engine = await IOCContainer.engine()
        await engine.dispose()
        await IOCContainer.tear_down()

```
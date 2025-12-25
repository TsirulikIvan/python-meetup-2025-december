# DATABASE.md

## Назначение

Этот документ описывает **контракт database слоя**.

Database слой отвечает ТОЛЬКО за:
- хранение данных
- извлечение данных
- простые query-операции

---

## Инструменты

- SQLAlchemy (async)
- Advanced Alchemy
- Alembic

---

## Структура

```text
project_name/database/
├── __init__.py
├── connection.py
├── models.py
├── repositories.py
└── migrations/
```

## connection.py

- Создаёт engine и session factory

- Не содержит бизнес-логики

- Используется через DI

## models.py

- models.py

- Только ORM-модели

- Без методов с логикой

- Допустимы:
  - поля
  - constraints
  - relationships

## repositories.py
Репозитории:
- инкапсулируют доступ к данным

- содержат:

  - CRUD 
  - query methods

- НЕ содержат:
  - бизнес-правил
  - валидаций
  - side effects

## Ошибки
- Ошибки ORM (например NotFound) пробрасываются вверх
- Маппинг в HTTP — responsibility application layer
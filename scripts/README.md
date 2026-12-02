# Scripts

Синтетические Python-скрипты для демо-проекта **TP** (Test Project).

## Назначение

Эти скрипты генерируют синтетические данные для тестирования промптов
`capacity-assessment.md` и `program-3p-report.md`. Они **не предназначены**
для продакшена — все данные хардкод, URL Jira — `localhost:8080`.

## Скрипты

### `capacity_assessment.py`

Получает данные задач из Jira и формирует оценку ёмкости портфеля.

**Что делает:**
1. Запрашивает задачи проекта `TP` через Jira REST API
2. Разбивает на спринты (TP-20..29 → Sprint 1, TP-30..39 → Sprint 2)
3. Выводит синтезированную модель команды: состав, capacity, операционный шум
4. Выводит параметры новой программы (объём, роли, длительность)

**Запуск:**
```powershell
python scripts/capacity_assessment.py
```

**Зависимости:** `requests`

```powershell
pip install requests
```

### `add_capacity_to_jira.py`

Добавляет данные о ёмкости в описания задач Jira.

**Что делает:**
1. Определяет модель команды по ролям (Senior Backend, Junior Backend, Senior Frontend, DevOps)
2. Назначает задачи ролям с оценкой трудозатрат
3. Обновляет description каждой задачи, добавляя блок `CAPACITY_DATA`

**Запуск:**
```powershell
python scripts/add_capacity_to_jira.py
```

**Зависимости:** `requests`

```powershell
pip install requests
```

## Конфигурация

Оба скрипта используют одинаковые параметры подключения:

| Параметр | Значение | Описание |
|----------|----------|----------|
| `BASE_URL` | `http://localhost:8080` | Адрес Jira-сервера |
| `AUTH` | `("rsokolov", "1357924680")` | Логин/пароль (заменить на токен) |
| `PROJECT_KEY` | `TP` | Ключ проекта |

## Использование с промптами

1. Запустить `capacity_assessment.py` → получить оценку ёмкости
2. Скопировать вывод в промпт `capacity-assessment.md`
3. Запустить `add_capacity_to_jira.py` → обогатить задачи данными
4. Использовать данные из Jira для `program-3p-report.md`

## Безопасность

- Скрипты используют `verify=False` для SSL — только для локальных демо
- В продакшене замените `AUTH` на токен через заголовок `Authorization: Bearer <token>`
- Никогда не коммитьте реальные учётные данные

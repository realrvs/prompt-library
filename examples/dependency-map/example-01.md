# Пример: dependency-map.md

## Входные данные

**ПАРАМЕТРЫ:**
- N = 2 документа
- Документы:
  - Doc-1: architecture-v2.md — «Платёжное ядро (payments-core / PCS) зависит от Data Pipeline (data-pipeline) для миграции данных. Data Pipeline вызывает API Gateway (api-gw) для чтения событий.»
  - Doc-2: integration-plan.md — «API Gateway вызывает платёжное ядро (payments-core / PCS) для обработки транзакций. Data Pipeline зависит от API Gateway для получения событий.»
- Ownership map: payments-core → Team A, api-gw → Team B, data-pipeline → Team C

**Ожидаемый результат:**

### Таблица 0 — ПСЕВДОНИМЫ

| Каноническое имя | Псевдонимы | Документы | Основание слияния |
|------------------|------------|-----------|-------------------|
| payments-core | PCS | Doc-1, Doc-2 | Расшифровка: "payments-core (PCS)" в Doc-1 |

### Таблица 1 — ГРАФ ЗАВИСИМОСТЕЙ

| Источник (A) | Цель (B) | Тип связи | Владелец A / Владелец B | Трассировка |
|--------------|----------|-----------|------------------------|-------------|
| api-gw | payments-core | sync | Team B / Team A | Doc-2 |
| data-pipeline | api-gw | event | Team C / Team B | Doc-1, Doc-2 |
| payments-core | data-pipeline | n/a | Team A / Team C | Doc-1, Doc-2 |

### Таблица 2 — UNOWNED

нет записей

### Таблица 3 — CONFLICTING

| Тип конфликта | Узел или Ребро | Утверждение A | Утверждение B | Характер расхождения | Владелец (если согласован) |
|--------------|----------------|---------------|---------------|----------------------|---------------------------|
| Направление | payments-core ↔ data-pipeline | Doc-1: «payments-core зависит от Data Pipeline» | Doc-2: «Data Pipeline зависит от API Gateway» (косвенно) | A→B в Doc-1, B→A в Doc-2 через api-gw | CONFLICT |

### Таблица 4 — CIRCULAR

нет записей

### Таблица 5 — POSSIBLE ALIASES

нет записей

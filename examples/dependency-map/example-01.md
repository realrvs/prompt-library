# Пример: dependency-map.md

## Входные данные

**ПАРАМЕТРЫ:**
- N = 2 документа
- Документы:
  - Doc-1: architecture-v2.md
    - §Зависимости: «Платёжное ядро (payments-core / PCS) зависит от API Gateway (api-gw) для обработки транзакций.»
    - §Зависимости: «Data Pipeline (data-pipeline) вызывает API Gateway (api-gw) для чтения событий.»
  - Doc-2: integration-plan.md
    - §Зависимости: «API Gateway (api-gw) вызывает платёжное ядро (payments-core / PCS) для обработки транзакций.»
    - §Типы связи: «Data Pipeline вызывает API Gateway по event-каналу.»
- Ownership map: payments-core → Team A, api-gw → Team B, data-pipeline → Team C

**Ожидаемый результат:**

### Таблица 0 — ПСЕВДОНИМЫ

| Каноническое имя | Псевдонимы | Документы | Основание слияния |
|------------------|------------|-----------|-------------------|
| payments-core | PCS | Doc-1, Doc-2 | Расшифровка: "payments-core (PCS)" в Doc-1, Doc-2 |

### Таблица 1 — ГРАФ ЗАВИСИМОСТЕЙ

| Источник (A) | Цель (B) | Тип связи | Владелец A / Владелец B | Трассировка |
|--------------|----------|-----------|------------------------|-------------|
| data-pipeline | api-gw | event | Team C / Team B | Doc-1 §Зависимости, Doc-2 §Типы связи |

### Таблица 2 — UNOWNED

нет записей

### Таблица 3 — CONFLICTING

| Тип конфликта | Узел или Ребро | Утверждение A | Утверждение B | Характер расхождения | Владелец (если согласован) |
|--------------|----------------|---------------|---------------|----------------------|---------------------------|
| Направление | payments-core → api-gw | Doc-1 §Зависимости: «payments-core зависит от API Gateway» | Doc-2 §Зависимости: «API Gateway вызывает payments-core» | A→B в Doc-1, B→A в Doc-2 (обратная зависимость) | CONFLICT |
| Тип связи | data-pipeline → api-gw | Doc-1 §Зависимости: «Data Pipeline вызывает API Gateway для чтения событий» | Doc-2 §Типы связи: «Data Pipeline вызывает API Gateway по event-каналу» | Разные основания для типа связи, но оба указывают на event | CONFLICT |

### Таблица 4 — CIRCULAR

нет записей

### Таблица 5 — POSSIBLE ALIASES

нет записей

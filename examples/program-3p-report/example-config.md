---
# CONFIG FILE: program-3p-report
# RECOMMENDATION #1: Example config with all fields filled
---

# Program identification
program_name: "Миграция на единый API-шлюз"
owner: "Иванов А.С."
program_id: PROG-2026-003

# Configuration paths (RECOMMENDATION #3)
config_folder: "D:\\projects\\programs\\config"
reports_folder: "D:\\projects\\programs\\reports"

# Charter (REQUIRED)
charter:
  url: "https://confluence.example.com/pages/charter/api-gateway-migration"
  last_verified: "2026-11-15"

# Sources (only these will be read)
sources:
  - name: "EvaProject - задачи"
    type: "evaproject"
    url: "https://eva.example.com/projects/api-gateway/issues"
    fields: [status, assignee, due_date, milestone]
  - name: "GitVerse - issues"
    type: "gitverse"
    url: "https://git.example.com/api-gateway/issues"
    fields: [status, labels, assignee]
  - name: "GitVerse - репозиторий"
    type: "gitverse-repo"
    url: "https://git.example.com/api-gateway"
    fields: [pr_status, build_status]
  - name: "EvaWiki - документация"
    type: 'evawiki'
    url: "https://wiki.example.com/api-gateway-spec"
    fields: [scope, milestones]
  - name: "Slack - канал #api-gateway-dev"
    type: "slack"
    url: "https://slack.example.com/channels/api-gateway-dev"
    note: "Только контекст. Решения подтверждать в EvaProject/EvaWiki."

# Dependencies tracking links
dependencies:
  - name: "Платежный модуль"
    owner: "Петров В.В."
    tracking_url: "https://eva.example.com/projects/payment-module"
    impact: "Критическая: задержка сдвигает веху V3"
  - name: "Кабинет клиента"
    owner: "Сидорова Е.А."
    tracking_url: "https://eva.example.com/projects/client-cabinet"
    impact: "Средняя: зависит от API-шлюза для авторизации"

# Milestones (from charter, for reference)
milestones:
  - name: "V1: Базовый шлюз"
    planned_date: "2026-10-01"
    status: "completed"
  - name: "V2: Авторизация OAuth2"
    planned_date: "2026-11-15"
    status: "in_progress"
  - name: "V3: Интеграция с платежным модулем"
    planned_date: "2026-12-20"
    status: "not_started"
  - name: "V4: Полный переход клиентов"
    planned_date: "2027-02-28"
    status: "not_started"

# Date of the last report
last_report_date: "2026-11-01"

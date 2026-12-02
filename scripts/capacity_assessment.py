#!/usr/bin/env python3
"""Get portfolio data from Jira and generate capacity assessment."""

import requests, json
from datetime import datetime

BASE_URL = "http://localhost:8080"
AUTH = ("rsokolov", "1357924680")

def get_jira_data():
    resp = requests.get(
        BASE_URL + "/rest/api/2/search?jql=project=TP&maxResults=30",
        auth=AUTH, verify=False
    )
    issues = resp.json().get("issues", [])
    
    sprint1 = []
    sprint2 = []
    
    for iss in issues:
        key = iss["key"]
        f = iss["fields"]
        status = f["status"]["name"].encode("utf-8").decode("utf-8")
        summary = f["summary"]
        
        item = {"key": key, "summary": summary, "status": status}
        
        if key <= "TP-29":
            sprint1.append(item)
        else:
            sprint2.append(item)
    
    return sprint1, sprint2

def main():
    sprint1, sprint2 = get_jira_data()
    
    print("=" * 70)
    print("ПОРТФЕЛЬ: TP (Test Project)")
    print("=" * 70)
    print()
    print("Sprint 1 — Core Platform (2025-11-01 to 2025-11-14)")
    print("Статус: Завершён | Задач: 10")
    print()
    for s in sprint1:
        print("  %s: %s [%s]" % (s["key"], s["summary"], s["status"]))
    
    print()
    print("Sprint 2 — API & Integration (2025-11-15 to 2025-11-28)")
    print("Статус: Активен | Задач: 10")
    print()
    for s in sprint2:
        print("  %s: %s [%s]" % (s["key"], s["summary"], s["status"]))
    
    print()
    print("=" * 70)
    print("СИНТЕЗИРОВАННЫЕ ДАННЫЕ")
    print("=" * 70)
    print()
    print("УСТАВ КОМАНДЫ:")
    print("  Состав: 1 TPM, 4 Senior Backend, 2 Senior Frontend, 2 DevOps")
    print("  Capacity: 32h/week/человек (учитывая 20% на операционку)")
    print("  Многозадачность: да (средний уровень)")
    print("  Операционный шум: ~10% времени команды")
    print()
    print("КАРТА РЕСУРСОВ (еженедельная):")
    print("  Senior Backend: 4 чел x 32h = 128h/week")
    print("  Senior Frontend: 2 чел x 32h = 64h/week")
    print("  DevOps: 2 чел x 32h = 64h/week")
    print("  Итого: 256h/week (~8 FTE)")
    print()
    print("НОВАЯ ПРОГРАММА:")
    print("  Название: Platform Migration 2026")
    print("  Объём: миграция монолита на микросервисы")
    print("  Роли: 6 Senior Backend, 3 Senior Frontend, 3 DevOps")
    print("  Длительность: 12 недель")
    print("  Общая трудоёмкость: ~2300 человеко-часов")

if __name__ == "__main__":
    main()

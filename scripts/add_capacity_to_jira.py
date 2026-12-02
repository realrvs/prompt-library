#!/usr/bin/env python3
"""Add capacity data to existing Jira tasks via description updates."""

import requests, json, re
from datetime import datetime

BASE_URL = "http://localhost:8080"
AUTH = ("rsokolov", "1357924680")
PROJECT_KEY = "TP"

# Team capacity model
# Roles and their weekly capacity (hours)
TEAM_ROLES = {
    "Senior Backend": {"hours_per_week": 30, "count": 2},
    "Junior Backend": {"hours_per_week": 35, "count": 1},
    "Senior Frontend": {"hours_per_week": 30, "count": 1},
    "DevOps": {"hours_per_week": 25, "count": 1},
}

# Assign tasks to roles with effort estimates
TASK_ASSIGNMENTS = {
    # Sprint 1 - completed
    "TP-20": {"role": "DevOps", "effort_hours": 40, "effort_weeks": 2},
    "TP-21": {"role": "Senior Backend", "effort_hours": 60, "effort_weeks": 2},
    "TP-22": {"role": "Senior Backend", "effort_hours": 40, "effort_weeks": 1},
    "TP-23": {"role": "Senior Backend", "effort_hours": 80, "effort_weeks": 3},
    "TP-24": {"role": "Senior Backend", "effort_hours": 30, "effort_weeks": 1},
    "TP-25": {"role": "DevOps", "effort_hours": 30, "effort_weeks": 1},
    "TP-26": {"role": "Senior Backend", "effort_hours": 40, "effort_weeks": 1},
    "TP-27": {"role": "Senior Backend", "effort_hours": 50, "effort_weeks": 2},
    "TP-28": {"role": "Senior Backend", "effort_hours": 30, "effort_weeks": 1},
    "TP-29": {"role": "Senior Backend", "effort_hours": 20, "effort_weeks": 1},
    # Sprint 2 - active
    "TP-30": {"role": "Senior Backend", "effort_hours": 60, "effort_weeks": 2},
    "TP-31": {"role": "Senior Backend", "effort_hours": 80, "effort_weeks": 3},
    "TP-32": {"role": "Senior Backend", "effort_hours": 60, "effort_weeks": 2},
    "TP-33": {"role": "Senior Backend", "effort_hours": 40, "effort_weeks": 1},
    "TP-34": {"role": "Senior Frontend", "effort_hours": 70, "effort_weeks": 2},
    "TP-35": {"role": "Senior Backend", "effort_hours": 50, "effort_weeks": 2},
    "TP-36": {"role": "Senior Backend", "effort_hours": 60, "effort_weeks": 2},
    "TP-37": {"role": "DevOps", "effort_hours": 50, "effort_weeks": 2},
    "TP-38": {"role": "Senior Backend", "effort_hours": 40, "effort_weeks": 1},
    "TP-39": {"role": "Senior Frontend", "effort_hours": 50, "effort_weeks": 2},
}

def api_get(path):
    r = requests.get(BASE_URL + path, auth=AUTH, verify=False)
    return r.status_code, r.json() if r.status_code == 200 else None

def update_issue_description(key, new_desc):
    code, data = api_get("/rest/api/2/issue/" + key)
    if code != 200:
        print(f"  ERROR getting {key}")
        return False
    
    current_desc = data.get("fields", {}).get("description", "")
    # Append capacity data to description
    separator = "\n---\n"
    full_desc = current_desc + separator + new_desc if current_desc else new_desc
    
    payload = {
        "fields": {
            "description": full_desc
        }
    }
    code2 = requests.put(
        BASE_URL + "/rest/api/2/issue/" + key,
        auth=AUTH, verify=False, json=payload
    ).status_code
    return code2 in (200, 201)

def main():
    print("Adding capacity data to Jira tasks...")
    print()
    
    for key, data in TASK_ASSIGNMENTS.items():
        desc = (
            f"CAPACITY_DATA\n"
            f"Role: {data['role']}\n"
            f"Effort Hours: {data['effort_hours']}\n"
            f"Effort Weeks: {data['effort_weeks']}\n"
            f"Team Size: {TEAM_ROLES[data['role']]['count']}\n"
            f"Capacity per Role: {TEAM_ROLES[data['role']]['hours_per_week']}h/week"
        )
        success = update_issue_description(key, desc)
        status = "OK" if success else "FAIL"
        print(f"  [{status}] {key}: {data['role']} ({data['effort_hours']}h, {data['effort_weeks']}w)")

if __name__ == "__main__":
    main()

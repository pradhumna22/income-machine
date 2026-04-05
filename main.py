#!/usr/bin/env python3
# main.py — entry point called by cron
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import date, timedelta
from agents.manager_agent import ManagerAgent

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "daily"
    manager = ManagerAgent()

    if mode == "daily":
        manager.run_daily()
    elif mode == "newsletter":
        today = date.today()
        week = [(today - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]
        manager.run_weekly_newsletter(week)
    else:
        print(f"Unknown mode: {mode}. Use 'daily' or 'newsletter'")
        sys.exit(1)

if __name__ == "__main__":
    main()

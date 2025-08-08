# app/scheduler.py

from apscheduler.schedulers.background import BackgroundScheduler
import requests

def trigger_rebuild_job():
    print("[Scheduler] Triggering rebuild recommendations...")
    try:
        response = requests.post("http://localhost:8000/recommend/rebuild")
        if response.status_code == 200:
            print("[Scheduler] Rebuild triggered successfully!")
        else:
            print(f"[Scheduler] Failed to trigger rebuild: {response.status_code} {response.text}")
    except Exception as e:
        print(f"[Scheduler] Error calling rebuild API: {e}")

def start_scheduler(run_every_seconds=None, run_every_minutes=None, run_every_hours=None):
    scheduler = BackgroundScheduler()

    scheduler.add_job(
        trigger_rebuild_job,
        'interval',
        seconds=run_every_seconds or 0,
        minutes=run_every_minutes or 0,
        hours=run_every_hours or 0,
        id="rebuild_recommend_job",
        replace_existing=True
    )

    scheduler.start()
    print(f"[Scheduler] Started: rebuild will run every {run_every_hours or 0}h {run_every_minutes or 0}m {run_every_seconds or 0}s.")

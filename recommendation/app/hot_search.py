# app/hot_search.py

import os
import json
from collections import Counter
import datetime

HOT_SEARCH_FILE = "logs/hot_search.json"

# Load dữ liệu hot search
def load_hot_search():
    if os.path.exists(HOT_SEARCH_FILE):
        with open(HOT_SEARCH_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {}
    return data  # ❗️Lưu dạng dict theo ngày

# Save dữ liệu hot search
def save_hot_search(counter: dict):
    with open(HOT_SEARCH_FILE, "w", encoding="utf-8") as f:
        json.dump(counter, f, ensure_ascii=False, indent=2)

# Ghi lại 1 query search theo ngày
def record_search_query(query: str):
    counter = load_hot_search()
    query = query.lower().strip()
    today = datetime.date.today().isoformat()

    if today not in counter:
        counter[today] = {}

    if query:
        counter[today][query] = counter[today].get(query, 0) + 1

    save_hot_search(counter)

# Gom hot search theo phạm vi: all / today / this_week
def get_top_hot_search(top_n: int = 10, scope: str = "all", prefix: str = None):
    counter = load_hot_search()

    today_counter = Counter()

    if scope == "today":
        today = datetime.date.today().isoformat()
        today_counter = Counter(counter.get(today, {}))
    elif scope == "this_week":
        today = datetime.date.today()
        week_counter = Counter()
        for i in range(7):
            day = (today - datetime.timedelta(days=i)).isoformat()
            if day in counter:
                week_counter.update(counter[day])
        today_counter = week_counter
    else:  # scope = all
        all_counter = Counter()
        for day_counts in counter.values():
            all_counter.update(day_counts)
        today_counter = all_counter

    # Filter theo prefix nếu có
    if prefix:
        prefix = prefix.lower()
        today_counter = Counter({kw: cnt for kw, cnt in today_counter.items() if kw.startswith(prefix)})

    return today_counter.most_common(top_n)

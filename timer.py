#!/usr/bin/env python3
import time
import json
import sys
import os
import subprocess
from datetime import date
from pathlib import Path

DATA_FILE = Path.home() / ".focus_timer_data.json"

PRESETS = {
    "focus": 25 * 60,
    "short": 5 * 60,
    "long": 15 * 60,
}

BAR_WIDTH = 40


def load_data():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text())
        except Exception:
            pass
    return {"streaks": {}, "sessions_today": 0, "last_date": None}


def save_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=2))


def update_streak(data):
    today = str(date.today())
    yesterday = str(date.fromordinal(date.today().toordinal() - 1))

    if data["last_date"] == today:
        data["sessions_today"] += 1
    else:
        data["sessions_today"] = 1
        if data["last_date"] == yesterday:
            data["streaks"][today] = data["streaks"].get(yesterday, 1) + 1
        else:
            data["streaks"][today] = 1

    data["last_date"] = today
    return data


def current_streak(data):
    today = str(date.today())
    return data["streaks"].get(today, 0)


def render_bar(elapsed, total):
    filled = int(BAR_WIDTH * elapsed / total)
    bar = "█" * filled + "░" * (BAR_WIDTH - filled)
    pct = int(100 * elapsed / total)
    return f"[{bar}] {pct}%"


def fmt_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"


def play_sound():
    try:
        subprocess.run(["afplay", "/System/Library/Sounds/Glass.aiff"], check=False)
    except Exception:
        print("\a", end="", flush=True)


def run_timer(label, duration):
    print(f"\n  {label.upper()} — {fmt_time(duration)}")
    print("  Press Ctrl+C to cancel\n")

    start = time.time()
    try:
        while True:
            elapsed = time.time() - start
            remaining = duration - elapsed
            if remaining <= 0:
                break
            bar = render_bar(elapsed, duration)
            print(f"\r  {bar}  {fmt_time(remaining)} left  ", end="", flush=True)
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\n\n  Session cancelled.")
        return False

    print(f"\r  {render_bar(duration, duration)}  00:00 done  ")
    return True


def print_stats(data):
    today = str(date.today())
    streak = current_streak(data)
    sessions = data["sessions_today"] if data["last_date"] == today else 0
    flame = "🔥" if streak >= 2 else "✦"
    print(f"\n  {flame}  Day streak: {streak}  |  Sessions today: {sessions}\n")


def menu():
    print("\n  ┌─────────────────────────┐")
    print("  │      FOCUS TIMER        │")
    print("  ├─────────────────────────┤")
    print("  │  1  Focus      25 min   │")
    print("  │  2  Short break  5 min  │")
    print("  │  3  Long break  15 min  │")
    print("  │  4  Custom              │")
    print("  │  q  Quit                │")
    print("  └─────────────────────────┘")


def main():
    print("\n  Velkommen til Focus Timer! 🎯")
    data = load_data()

    while True:
        print_stats(data)
        menu()
        choice = input("\n  Choose: ").strip().lower()

        if choice == "q":
            print("\n  See you next session!\n")
            break
        elif choice == "1":
            label, duration = "Focus", PRESETS["focus"]
        elif choice == "2":
            label, duration = "Short break", PRESETS["short"]
        elif choice == "3":
            label, duration = "Long break", PRESETS["long"]
        elif choice == "4":
            try:
                minutes = int(input("  Minutes: ").strip())
                label, duration = f"Custom {minutes}m", minutes * 60
            except ValueError:
                print("  Invalid number.")
                continue
        else:
            print("  Unknown option.")
            continue

        completed = run_timer(label, duration)

        if completed and choice == "1":
            data = update_streak(data)
            save_data(data)
            streak = current_streak(data)
            sessions = data["sessions_today"]
            print(f"\n  Session complete! 🎉")
            print(f"  Day streak: {streak}  |  Sessions today: {sessions}")
            play_sound()


if __name__ == "__main__":
    main()

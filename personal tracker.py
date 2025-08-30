from pushbullet import Pushbullet
import schedule
import time
from datetime import datetime
import csv
import os

# Replace with your Pushbullet API Key
API_KEY = "o.TpJ0Ae3t2P2ebAqX5qtYBZHx2nvah20M"
pb = Pushbullet(API_KEY)

# Office timings in 24-hour format
office_start_time = "12:50"  # 12:50 PM
office_end_time = "20:00"    # 8:00 PM
start_time = None  # To store the start time
log_file = "office_log.csv"  # CSV file for logging

# Function to send notifications
def send_notification(title, message):
    try:
        pb.push_note(title, message)
        print(f"Notification sent: {title} - {message}")
    except Exception as e:
        print(f"Failed to send notification: {e}")

# Function to log work hours into CSV
def log_work(start_time, end_time, duration):
    file_exists = os.path.isfile(log_file)
    with open(log_file, mode="a", newline="") as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(["Date", "Start Time", "End Time", "Worked Hours", "Worked Minutes"])
        writer.writerow([
            start_time.strftime("%Y-%m-%d"),
            start_time.strftime("%H:%M:%S"),
            end_time.strftime("%H:%M:%S"),
            int(duration.total_seconds() // 3600),
            int((duration.total_seconds() % 3600) // 60)
        ])

# Function to mark the start of office time
def start_work():
    global start_time
    start_time = datetime.now()
    send_notification("Office Tracker", "Your office time has started.")

# Function to mark the end of office time
def end_work():
    global start_time
    if start_time:
        end_time = datetime.now()
        work_duration = end_time - start_time
        hours, remainder = divmod(work_duration.total_seconds(), 3600)
        minutes, _ = divmod(remainder, 60)

        message = f"You worked for {int(hours)} hours and {int(minutes)} minutes."
        send_notification("Office Tracker", f"Office time has ended.\n{message}")

        # Log into CSV
        log_work(start_time, end_time, work_duration)

        start_time = None
    else:
        send_notification("Office Tracker", "Office time ended, but no start time was recorded.")

# Schedule notifications
schedule.every().day.at(office_start_time).do(start_work)
schedule.every().day.at(office_end_time).do(end_work)

# Run the scheduler
print("Tracker is running. Notifications will be sent to your phone.")
while True:
    schedule.run_pending()
    time.sleep(1)

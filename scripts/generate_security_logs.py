#!/usr/bin/env python3
import csv
import random
import datetime
import ipaddress

OUT = "data/security_logs.csv"
NUM_ROWS = 1200

# realistic-looking users and their usual regions
users = [
    ("ajohnson", "New York"),
    ("mbrown", "San Francisco"),
    ("sngoma", "Nairobi"),
    ("rpatel", "London"),
    ("lwang", "Shanghai"),
    ("kgarcia", "Mexico City"),
    ("tnguyen", "Ho Chi Minh City"),
    ("ehansen", "Copenhagen"),
    ("jdoe", "Austin"),
    ("msantos", "Johannesburg"),
]

devices = ["Windows Laptop", "MacBook Pro", "iPhone", "Android Phone", "Linux Workstation", "iPad", "Chromebook"]
login_statuses = ["success", "failure", "locked"]
event_types = [
    "login",
    "logout",
    "file_access",
    "privilege_escalation",
    "config_change",
    "password_change",
    "auth_failure",
    "suspicious_ip_detected",
    "brute_force_attempt",
    "port_scan_detected",
]

locations = ["New York", "San Francisco", "Nairobi", "London", "Shanghai", "Mexico City", "Ho Chi Minh City", "Copenhagen", "Austin", "Johannesburg", "Berlin", "Toronto"]

# helper to generate semi-real IPs from ranges
ip_ranges = [
    ("3.0.0.0", "3.255.255.255"),    # AWS US
    ("13.0.0.0", "13.255.255.255"),  # AWS US
    ("52.0.0.0", "52.255.255.255"),  # AWS
    ("34.0.0.0", "34.255.255.255"),  # Google Cloud
    ("102.0.0.0", "102.255.255.255"),# APAC-like
    ("196.0.0.0", "196.255.255.255"),# Africa-like
    ("185.0.0.0", "185.255.255.255"),# Europe-like
]

def random_ip():
    r = random.choice(ip_ranges)
    start = int(ipaddress.IPv4Address(r[0]))
    end = int(ipaddress.IPv4Address(r[1]))
    return str(ipaddress.IPv4Address(random.randint(start, end)))

# timestamp window: last 90 days from today
today = datetime.datetime.now()
start_date = today - datetime.timedelta(days=90)

with open(OUT, "w", newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(["timestamp","user","ip_address","login_status","failed_attempts","access_location","device","event_type"])

    for i in range(1, NUM_ROWS + 1):
        # time spread
        delta = random.random() * (today - start_date).total_seconds()
        ts = start_date + datetime.timedelta(seconds=delta)
        timestamp = ts.isoformat(sep=" ", timespec='seconds')

        user, home_loc = random.choice(users)
        device = random.choice(devices)

        # most logins successful; some failures; rare locks
        p = random.random()
        if p < 0.8:
            login_status = "success"
        elif p < 0.95:
            login_status = "failure"
        else:
            login_status = "locked"

        # failed_attempts correlate
        if login_status == "success":
            failed_attempts = 0
        elif login_status == "failure":
            failed_attempts = random.randint(1, 5)
        else:
            failed_attempts = random.randint(3, 10)

        # event type: mostly login/logout/file_access; include suspicious types occasionally
        if login_status == "failure" and random.random() < 0.2:
            event_type = "brute_force_attempt"
        elif random.random() < 0.02:
            event_type = random.choice(["port_scan_detected", "suspicious_ip_detected", "privilege_escalation"])
        else:
            event_type = random.choices(
                population=["login","logout","file_access","password_change","auth_failure","config_change"],
                weights=[0.4,0.1,0.3,0.05,0.1,0.05],
                k=1
            )[0]

        # access location: usually home region, sometimes different (suspicious)
        if random.random() < 0.92:
            access_location = home_loc
        else:
            access_location = random.choice([loc for loc in locations if loc != home_loc])

        # introduce clearly suspicious rows: IP location mismatch or known bad events
        ip = random_ip()

        # Inject a small fraction of clearly suspicious events: abnormal IP + unusual location
        if random.random() < 0.03:
            # suspicious IP from distant range + event
            ip = random_ip()
            if random.random() < 0.5:
                event_type = "suspicious_ip_detected"
            else:
                event_type = "brute_force_attempt"
            # mark as failure often
            login_status = random.choice(["failure","locked"]) if random.random() < 0.7 else login_status
            if login_status != "success":
                failed_attempts = max(1, failed_attempts)
            # access from different location
            access_location = random.choice([loc for loc in locations if loc != home_loc])

        writer.writerow([timestamp, user, ip, login_status, failed_attempts, access_location, device, event_type])

print(f"Wrote {NUM_ROWS} rows to {OUT}")

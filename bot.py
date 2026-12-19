import os, json, requests
from datetime import datetime
from zoneinfo import ZoneInfo

TOKEN = os.environ["BOT_TOKEN"]
CHANNEL = os.environ["CHANNEL_ID"]

# Qoʻqon koordinatalari
LAT, LON = 40.5286, 70.9425
TZ = ZoneInfo("Asia/Tashkent")

# Vaqtlarni islom.uz ga moslash uchun daqiqalarda tuzatish (+/-)
ADJUST = {"Fajr": 0, "Dhuhr": 0, "Asr": 0, "Maghrib": 0, "Isha": 0}

today = datetime.now(TZ)
date_api = today.strftime("%d-%m-%Y")
date_show = today.strftime("%d.%m.%Y")

r = requests.get(
    f"https://api.aladhan.com/v1/timings/{date_api}",
    params={
        "latitude": LAT,
        "longitude": LON,
        "method": 3,        # Muslim World League
        "school": 1,        # Hanafiy (Asr uchun)
        "timezonestring": "Asia/Tashkent",
    },
    timeout=30,
)
r.raise_for_status()
t = r.json()["data"]["timings"]

def fmt(key):
    h, m = map(int, t[key].split()[0].split(":"))
    total = h * 60 + m + ADJUST[key]
    return f"{total // 60}:{total % 60:02d}"

options = [
    f"Bomdod {fmt('Fajr')}",
    f"Peshin {fmt('Dhuhr')}",
    f"Asr {fmt('Asr')}",
    f"Shom {fmt('Maghrib')}",
    f"Hufton {fmt('Isha')}",
]

resp = requests.post(
    f"https://api.telegram.org/bot{TOKEN}/sendPoll",
    data={
        "chat_id": CHANNEL,
        "question": f"{date_show} namoz vaqtlari (zikrullo)",
        "options": json.dumps(options, ensure_ascii=False),
        "is_anonymous": "true",
        "allows_multiple_answers": "true",
    },
    timeout=30,
)
print(resp.text)
resp.raise_for_status()

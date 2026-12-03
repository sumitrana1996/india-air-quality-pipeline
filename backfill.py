from datetime import date, timedelta
from main import extract
from transform import transform

for i in range(30, 0, -1):
    day = (date.today() - timedelta(days=i)).isoformat()
    extract(day)
    transform(day)
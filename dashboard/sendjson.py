import requests
from datetime import datetime, timedelta
import random

url = 'http://localhost:5000/api/data'

start_date = datetime(2026, 4, 1)
end_date = datetime(2026, 4, 30)
delta = end_date - start_date
random_seconds = random.randint(0, int(delta.total_seconds()))
random_date = start_date + timedelta(seconds=random_seconds)
date = random_date.strftime("%Y-%m-%d")
json_data = {
    "quantity" : random.randint(1, 50),
    "date" : datetime.today().strftime("%Y-%m-%d"),
    "customer_id" : random.randint(1, 110),
    "product_id" : random.randint(1, 3)
}
    

response = requests.post(url, json=json_data)
if response.status_code == 200:
    print('JSON data sent successfully!')
else:
    print('Failed to send JSON data:', response.status_code)
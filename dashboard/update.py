import requests

url = 'http://localhost:5000/temp'


response = requests.get(url)
if response.status_code == 200:
    print('endpoint called successfully!')
    print(response.json())
else:
    print('Failed to call endpoint:', response.status_code)
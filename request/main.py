import requests

url = "https://jsonplaceholder.typicode.com/posts/1"

try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()  # JSON -> Python dict
    print("Title:", data["title"])
    print("Body:", data["body"])

except requests.exceptions.Timeout:
    print("Request timeout হয়েছে!")
except requests.exceptions.RequestException as e:
    print("API call-এ সমস্যা হয়েছে:", e)

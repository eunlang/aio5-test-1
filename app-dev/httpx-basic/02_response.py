import httpx

response = httpx.get("https://api.open-meteo.com/v1/forecast",
                     params={"latitude": 37.5665, "longitude": 126.9780,
                             "current": "temperature_2m"},
                     timeout=10.0)

print("1) status_code :", response.status_code)
print("2) http_version:", response.http_version)
print("3) headers     :", response.headers["content-type"])
print("4) text 앞 60자 :", response.text[:60])
print("5) json() 타입  :", type(response.json()))
print("6) request.url :", response.request.url)

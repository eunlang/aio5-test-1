import httpx

url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 37.5665,
    "longitude": 126.9780,
    "current": "temperature_2m",
}

response = httpx.get(url, params=params, timeout=10.0)

print("상태 코드:", response.status_code)
print("실제로 나간 주소:", response.request.url)

data = response.json()
print("현재 기온:", data["current"]["temperature_2m"], data["current_units"]["temperature_2m"])
print("현재 기온:", data["current"]["temperature_2m"], data["current_units"]["temperature_2m"])
print(response)
print('+'*20)
print(response.content)
print('+'*20)
print(response.headers)
print('+'*20)
print(response.text)


class WeatherResponse(BaseModel):
    latitude: float
    longitude: float
    temperature: float
    time: str


@app.get("/weather", response_model=WeatherResponse)
async def weather(latitude: float = 36.8, longitude: float = 127.1):
    async with httpx.AsyncClient(timeout=5.0) as client:
        response = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m",
            },
        )
        data = response.json()

    return WeatherResponse(
        latitude=data["latitude"],
        longitude=data["longitude"],
        temperature=data["current"]["temperature_2m"],
        time=data["current"]["time"],
    )

return res
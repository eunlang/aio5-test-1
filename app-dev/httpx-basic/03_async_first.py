import asyncio
import httpx


async def main():
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": 37.5665, "longitude": 126.9780,
                    "current": "temperature_2m"},
        )
    print("상태 코드:", response.status_code)
    print("현재 기온:", response.json()["current"]["temperature_2m"])


asyncio.run(main())

import os
from collections import defaultdict

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from pyowm import OWM

# Carrega variáveis do .env sem sobrescrever as já definidas no ambiente.
load_dotenv()

mcp = FastMCP("weather")

owm = OWM(os.environ["OPENWEATHER_API_KEY"])
weather_manager = owm.weather_manager()


@mcp.tool()
def get_forecast(city: str, days: int = 3) -> str:
    """Retorna a previsão do tempo para uma cidade.

    Args:
        city: Nome da cidade, opcionalmente com o país. Ex.: "Recife,BR"
        days: Quantidade de dias de previsão (padrão: 3, máximo: 5)
    """
    # Plano gratuito do OpenWeather: previsão de 5 dias em intervalos de 3h.
    forecast = weather_manager.forecast_at_place(city, "3h").forecast

    # Agrupa os pontos de 3h por dia para resumir mín/máx.
    by_day = defaultdict(list)
    for weather in forecast:
        by_day[weather.reference_time("date").date()].append(weather)

    lines = [f"Previsão do tempo para {city} ({days} dia(s)):"]
    for date in sorted(by_day)[:days]:
        entries = by_day[date]
        temps = [w.temperature("celsius")["temp"] for w in entries]
        status = entries[len(entries) // 2].detailed_status  # próximo ao meio-dia
        lines.append(
            f"- {date}: mín {min(temps):.0f}°C / máx {max(temps):.0f}°C, {status}"
        )

    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")

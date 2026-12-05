import asyncio
import json
import logging
import os
import ssl
import sys
import urllib.error
import urllib.request
import certifi
from dotenv import load_dotenv

from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient

logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

_SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())


def load_config() -> tuple[str, str]:
    """Loads and validates OPENAI_API_KEY and SERPER_API_KEY from .env."""
    load_dotenv()
    openai_key = os.getenv("OPENAI_API_KEY")
    serper_key = os.getenv("SERPER_API_KEY")

    if not openai_key:
        print("Error: OPENAI_API_KEY is missing. Set it in your .env file.", file=sys.stderr)
        sys.exit(1)
    if not serper_key:
        print("Error: SERPER_API_KEY is missing. Set it in your .env file.", file=sys.stderr)
        sys.exit(1)

    return openai_key, serper_key


def _search_serper_sync(cleaned_loc: str, serper_key: str) -> str:
    """Queries Serper Google Search API and extracts answerBox + organic snippets."""
    payload = json.dumps(
        {
            "q": f"current weather {cleaned_loc}",
            "gl": "in",
            "hl": "en",
            "num": 5,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "https://google.serper.dev/search",
        data=payload,
        headers={
            "X-API-KEY": serper_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=10, context=_SSL_CONTEXT) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    lines: list[str] = []

    # Google's direct weather / answer box if returned by Serper
    answer_box = data.get("answerBox")
    if isinstance(answer_box, dict):
        ab_parts = [
            f"{k}: {v}"
            for k, v in answer_box.items()
            if isinstance(v, (str, int, float)) and k not in {"link", "title"}
        ]
        if ab_parts:
            lines.append("Direct Answer Box -> " + " | ".join(ab_parts))

    # Organic search snippets
    for item in data.get("organic", [])[:5]:
        title = (item.get("title") or "").strip()
        snippet = (item.get("snippet") or "").strip()
        if snippet:
            lines.append(f"- {title}: {snippet}" if title else f"- {snippet}")

    if not lines:
        return (
            f"No Serper search results were returned for '{cleaned_loc}'. "
            "Ask the user to verify the city name and try again."
        )

    return "\n".join(lines)


def _extract_text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [str(part) for part in content if part is not None]
        return "\n".join(parts)
    return str(content)


async def run_weather_turn(
    location: str,
    model_client: OpenAIChatCompletionClient,
    serper_key: str,
) -> str:
    """Runs WeatherNewsAgent for a single location query using Serper."""

    async def get_weather(loc: str) -> str:
        """Fetch current weather for a city using Google Search via Serper."""
        cleaned_loc = loc.strip()
        if not cleaned_loc:
            return "Location is empty. Please provide a valid city or region name."
        try:
            return await asyncio.to_thread(_search_serper_sync, cleaned_loc, serper_key)
        except urllib.error.HTTPError as e:
            logger.warning("Serper HTTP error %s for '%s'", e.code, cleaned_loc)
            return f"Serper API returned HTTP {e.code}. Check SERPER_API_KEY or quota."
        except Exception as e:
            logger.warning("Serper search failed for '%s': %s", cleaned_loc, e)
            return f"Weather lookup failed due to a search error: {e}"

    weather_assistant = AssistantAgent(
        name="WeatherNewsAgent",
        model_client=model_client,
        tools=[get_weather],
        reflect_on_tool_use=True,
        system_message=(
            "You are a weather news agent. When calling get_weather, normalize bare city names "
            "into 'City, State/Region, Country' (for example, pass 'Madurai, Tamil Nadu, India' instead of 'Madurai') "
            "so search results target the exact location. "
            "Respond clearly and concisely using only the tool output, including current conditions, "
            "temperature (in °C, converting from °F if needed), local time if available, and any active weather alerts. "
            "Do not invent data not present in the results. Avoid filler content."
        ),
    )

    result = await weather_assistant.run(task=f"Get the weather for {location}")
    if result and result.messages:
        return _extract_text(result.messages[-1].content)

    raise RuntimeError("Agent returned no messages.")


async def main() -> None:
    openai_key, serper_key = load_config()
    print("=== AutoGen Weather News Agent (Serper) ===")
    print("Type a city name (default: Chennai) or type 'exit' to quit.\n")

    model_client = OpenAIChatCompletionClient(
        model="gpt-4o-mini",
        api_key=openai_key,
    )

    try:
        while True:
            raw_input_city = input("Enter city [Chennai] (or 'exit'): ").strip()
            if raw_input_city.lower() in {"exit", "quit"}:
                print("Goodbye!")
                break

            city = raw_input_city or "Chennai"
            print(f"\nFetching weather for {city}...\n")
            print("-" * 50)
            try:
                report = await run_weather_turn(city, model_client, serper_key)
                print(report)
            except Exception as e:
                logger.error("Weather agent turn failed: %s", e)
                print("Unable to retrieve weather report right now.")
            finally:
                print("-" * 50 + "\n")
    finally:
        await model_client.close()


if __name__ == "__main__":
    asyncio.run(main())
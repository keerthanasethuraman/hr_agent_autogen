# AutoGen Weather News Agent

A command-line weather assistant built with Microsoft AutoGen AgentChat. It accepts a city name, searches for current weather information through the Serper Google Search API, and summarizes the returned facts with an OpenAI model.

## Features

- Interactive command-line interface
- OpenAI `gpt-4o-mini` model integration
- Live weather searches through the Serper Google Search API
- Environment-based API-key configuration
- Clean shutdown of OpenAI model clients
- Default city: `Chennai`
- Temperature conversion from Fahrenheit to Celsius when required

## Project Structure

```text
hr_agent_autogen/
├── weather_news.py    # Weather news agent using Serper
├── readme.py          # Generates README.md
├── README.md          # Generated project documentation
└── .env               # Local API-key configuration
```

## Prerequisites

- Python 3.10 or newer
- An OpenAI API key
- A Serper API key
- Internet access

## Setup

Create and activate a virtual environment:

```powershell
python -m venv venv-autogen
.\venv-autogen\Scripts\Activate.ps1
```

Install the required packages:

```powershell
python -m pip install python-dotenv certifi autogen-agentchat autogen-core "autogen-ext[openai]"
```

Create a `.env` file in the project root:

```dotenv
OPENAI_API_KEY=your_openai_api_key
SERPER_API_KEY=your_serper_api_key
```

Keep `.env` out of source control. The script validates both keys before starting the chat loop.

## Get Weather Information

Run:

```powershell
python weather_news.py
```

Enter a city name or press Enter to use Chennai. Type `exit` or `quit` to stop.

Example:

```text
Enter city [Chennai] (or 'exit'): Madurai
```

The weather agent sends a normalized location to Serper, converts available Fahrenheit temperatures to Celsius when needed, and summarizes only the returned search data.

## Configuration

| Variable | Used by | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | `weather_news.py` | Authenticates the OpenAI model client |
| `SERPER_API_KEY` | `weather_news.py` | Authenticates weather search requests |

The application uses `gpt-4o-mini`.

## Generate This README

To write `README.md` in the project directory:

```powershell
python readme.py
```

To write to another location:

```powershell
python readme.py --output docs/README.md
```

## Security Notes

- Never commit API keys or the `.env` file.
- The weather agent reports only data returned by Serper and should not be treated as an official weather warning source.

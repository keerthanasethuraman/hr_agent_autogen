import asyncio
import logging
import os
import sys
from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import TextMessage
from autogen_core import CancellationToken
from autogen_ext.models.openai import OpenAIChatCompletionClient

logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)
def load_api_key() -> str:
    """Loads and validates the OpenAI API key from environment variables."""
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("Error: OPENAI_API_KEY is missing or invalid.", file=sys.stderr)
        print("Please set it in your .env file or environment variables.", file=sys.stderr)
        sys.exit(1)
    return api_key

async def generate_job_description(role: str, lines: int = 5) -> str:
    """Initializes the AutoGen HR Assistant and generates a job description."""
    api_key = load_api_key()
    model_client = None

    try:
        # 1. Initialize the model client
        model_client = OpenAIChatCompletionClient(
            model="gpt-4o-mini",
            api_key=api_key,
        )

        # 2. Create the AssistantAgent with the HR persona
        hr_agent = AssistantAgent(
            name="hr_assistant",
            model_client=model_client,
            system_message=(
                "You are an HR assistant. Write clear, engaging and strictly "
                "formatted job descriptions. Follow line-count constraints strictly "
                "without adding conversational filler before or after.for location use 'Chennai,India' and for email use hr@company.com"
            ),
        )

        # 3. Construct the task message
        prompt = f"Write a {lines}-line job description for a {role}."
        task_message = TextMessage(content=prompt, source="user")

        # 4. Run the agent asynchronously
        response = await hr_agent.on_messages(
            messages=[task_message],
            cancellation_token=CancellationToken(),
        )

        # Extract the text content from the agent's response message
        if response and response.chat_message:
            return response.chat_message.content
        
        raise RuntimeError("Agent returned an empty response.")

    except Exception as e:
        logger.error(f"Failed to generate job description: {e}")
        raise
    finally:
        # 5. Always close the model client to clean up underlying HTTP sessions
        if model_client is not None:
            await model_client.close()


async def main() -> None:
    print("=== AutoGen HR Job Description Generator ===\n")
    
    # Allow user input with a sensible default matching your initial requirement
    user_role = input("Enter job title (press Enter for 'Junior Python Developer'): ").strip()
    role = user_role if user_role else "Junior Python Developer"

    print(f"\nGenerating 5-line description for: {role}...\n")
    print("-" * 50)

    try:
        description = await generate_job_description(role=role, lines=5)
        print(description)
    except Exception:
        print("\nCould not complete the request. Check your API key, billing quota, or network connection.")
        sys.exit(1)
    finally:
        print("-" * 50)


if __name__ == "__main__":
    # Entry point for the asyncio event loop
    asyncio.run(main())

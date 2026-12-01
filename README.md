# AutoGen HR Job Description Generator

A command-line application that uses Microsoft AutoGen and OpenAI to generate concise, professionally formatted job descriptions.

## Features

- Interactive job-title prompt
- Defaults to `Junior Python Developer`
- Generates a five-line job description
- Uses `Chennai, India` as the location
- Uses `hr@company.com` as the contact email
- Loads credentials from environment variables
- Safely closes the OpenAI model client after use

## Prerequisites

- Python 3.10 or newer
- An OpenAI API key

## Installation

Create and activate a virtual environment:

```powershell
python -m venv venv-autogen
venv-autogen\Scripts\Activate.ps1
```

Install the required packages:

```powershell
pip install python-dotenv autogen-agentchat autogen-core "autogen-ext[openai]"
```

## Configuration

Create a `.env` file in the project directory:

```dotenv
OPENAI_API_KEY=your_openai_api_key
```

Do not commit `.env` to version control.

## Usage

Run the application:

```powershell
python hr_agent.py
```

Enter a job title when prompted. Press Enter without a title to use the default:

```text
Enter job title (press Enter for 'Junior Python Developer'):
```

The application generates a five-line job description for the entered role.

## Project Structure

```text
hr_agent.py       Application entry point and AutoGen agent configuration
.env              Local environment variables
.gitignore        Git ignore configuration
venv-autogen/     Python virtual environment
```

## Model Configuration

- Model: `gpt-4o-mini`
- Agent: `hr_assistant`
- Framework: Microsoft AutoGen
- Default role: `Junior Python Developer`
- Output length: five lines

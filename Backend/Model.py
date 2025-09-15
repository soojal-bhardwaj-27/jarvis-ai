import os
import cohere
from rich import print
from dotenv import load_dotenv, dotenv_values
from cohere.types import UserMessage, ChatbotMessage

# Load API key
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))
env_vars = os.environ
CohereAPIkey = env_vars.get("COHERE_API_KEY")

if not CohereAPIkey:
    raise ValueError("❌ COHERE_API_KEY not found in .env file")

co = cohere.Client(api_key=CohereAPIkey)

# Creating a list of functions that the AI can call
funcs = {
    "exit", "general", "realtime", "open", "close", "play",
    "high", "low", "volume", "marketcap", "pe_ratio",
    "generate image", "system", "content", "google search",
    "youtube search", "reminder"
}

message = []

preamble = """
You are a very accurate Decision-Making Model, which decides what kind of a query is given to you.
You will decide whether a query is a 'general' query, a 'realtime' query, or is asking to perform any task or automation.
*** Do not answer any query, just decide what kind of query is given to you. ***
... (keep your full preamble here) ...
"""

# ✅ Pylance-compliant chat history
ChatHistory = [
    UserMessage(message="how are you?"),
    ChatbotMessage(message="general how are you?"),
    UserMessage(message="do you like pizza?"),
    ChatbotMessage(message="general do you like pizza?"),
    UserMessage(message="open chrome and tell me about mahatma gandhi."),
    ChatbotMessage(message="open chrome, general tell me about mahatma gandhi."),
    UserMessage(message="open chrome and firefox"),
    ChatbotMessage(message="open chrome, open firefox"),
    UserMessage(message="what is today's date and by the way remind me that i have a dancing performance on 5th aug at 11:00pm."),
    ChatbotMessage(message="general what is today's date, reminder 11:00pm 5th aug dancing performance"),
    UserMessage(message="chat with me."),
    ChatbotMessage(message="general chat with me.")
]

def FirstLayerDMM(prompt: str = "test"):
    message.append({"role": "User", "content": f"{prompt}"})

    stream = co.chat_stream(
        model="command-r-plus",
        message=prompt,
        temperature=0.7,
        chat_history=ChatHistory,
        prompt_truncation="OFF",
        connectors=[],
        preamble=preamble,
    )

    response = ""

    for event in stream:
        if event.event_type == "text-generation":
            response += event.text

    response = response.replace("\n", "")
    print(f"[DEBUG] Raw response from co.chat_stream: {response}")
    response = response.split(",")

    response = [i.strip() for i in response]
    print(f"[DEBUG] Split and stripped response: {response}")

    # keep only recognized commands
    response = [task for task in response if any(task.startswith(func) for func in funcs)]
    print(f"[DEBUG] Filtered response (intents): {response}")

    # fallback if nothing matched
    if not response:
        return [f"general {prompt}"]

    return response


if __name__ == "__main__":
    while True:
        user_input = input(">>> ")
        output = FirstLayerDMM(user_input)
        print(f"[cyan]{output}[/cyan]")

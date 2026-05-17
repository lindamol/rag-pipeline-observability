"""Hello Agent — a simple conversational AI agent."""
from anthropic import Anthropic
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

load_dotenv()
console = Console()
client = Anthropic()

SYSTEM_PROMPT = """You are a friendly AI study buddy.Keep answers short and simple."""
conversation_history = []

def chat(user_message):
    conversation_history.append({"role": "user",
                                 "content": user_message})
    response = client.messages.create(
        model="claude-sonnet-4-5",
        system=SYSTEM_PROMPT,
        max_tokens=200,
        messages=conversation_history  
    )
    assistant_message = response.content[0].text
    conversation_history.append({"role": "assistant", 
                                 "content": assistant_message})
    return assistant_message
def main():
    console.print(
        Panel.fit(
            "Hello Agent\nType quit to exit.",
            border_style="cyan",
        )
    )
    while True:
        user_input = Prompt.ask("You")
        if user_input.lower() == "quit":
            console.print("Goodbye! ")
            break
        response = chat(user_input)
        print("\nAgent:", response)

if __name__ == "__main__":
    main()
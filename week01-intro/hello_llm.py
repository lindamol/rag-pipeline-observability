"""
My first LLM API call.....
"""

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv() # Load environment variables from .env file*/

client = Anthropic() # Initialize the Anthropic client
                     #and automatically read the API key from the environment variable
# Making a request to the API to generate a response
response = client.messages.create(
    model="claude-sonnet-4-5",
    max_tokens=1024,
    messages=[
        {
            "role": "user",
            "content": "In exactly 3 sentences, explain what an AI agent is."
        }
    ]
)

print("Claude says:\n")
print(response.content[0].text) # Printing here the generated response from the API

print(
    f"\nTokens used — Input: {response.usage.input_tokens}, "
    f"Output: {response.usage.output_tokens}"
)
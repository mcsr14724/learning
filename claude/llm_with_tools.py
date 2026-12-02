from anthropic import Anthropic, beta_tool
from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

class response(BaseModel):
    location: str
    temperature: str
    description: str

@beta_tool
def get_weather(city:str):
    """Function for getting the weather of a city."""
    return f"The weather in {city} is sunny with a temperature of 25°C."

client = Anthropic(
    base_url="http://localhost:4000",
    api_key=os.getenv("LITELLM_MASTER_KEY")
)

runner = client.beta.messages.tool_runner(
    max_tokens=1024,
    model="gemini-flash",
    tools=[get_weather],
    output_format=response,
    messages=[
        {
            "role":"system",
            "content":"You are a helpful assistant that provides weather information."
        },
        {
            "role":"user",
            "content":"what is the weather in New York?"
        }
    ]
)

final_response = runner.until_done()

print(final_response.parsed_output)
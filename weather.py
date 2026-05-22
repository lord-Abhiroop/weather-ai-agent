import os
from dotenv import load_dotenv
import json
import requests
from pydantic import BaseModel, Field
from openai import OpenAI

load_dotenv()  
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY")
)
#Clean, complete API endpoint connection string
def get_weather(latitude: float, longitude: float):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,wind_speed_10m"
    response = requests.get(url)
    data = response.json()
    return data['current']

class GetWeatherArgs(BaseModel):
    latitude: float = Field(description="Latitude of the location")
    longitude: float = Field(description="Longitude of the location")
    model_config = {
        "extra": "forbid" 
    }

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather statistics for provided coordinates",
            "parameters": GetWeatherArgs.model_json_schema(),
            "strict": True
        }
    }
]

def main():
    user_input = input("You: ")
    messages = [
        {"role": "system", "content": "You are a helpful assistant that provides weather information based on user input coordinates."},
        {"role": "user", "content": f"What is the weather like at {user_input}?"}
    ]
    
    print("🛰️ Sending prompt + Pydantic schema layout to Groq...")
    
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile", 
        messages=messages,
        tools=tools
    )

    choice = completion.choices[0]
    
    # Check if Groq triggered a tool execution request
    if choice.message.tool_calls:
        tool_call = choice.message.tool_calls[0]
        function_name = tool_call.function.name
        
        arguments = json.loads(tool_call.function.arguments)
        print(f"\n🎯 Groq intercepted parameters: {arguments}")
        
        # 2. Route the arguments manually to the actual python function
        if function_name == "get_weather":
            live_weather = get_weather(
                latitude=arguments["latitude"],
                longitude=arguments["longitude"]
            )
            
            print(f"🌍 Live Server Metrics: {live_weather}")
            print(f"🌡️ Temp: {live_weather['temperature_2m']}°C | 💨 Wind: {live_weather['wind_speed_10m']} km/h")

    else:
        print("\n💬 Groq Response: Idiot")

if __name__ == "__main__":
    main()
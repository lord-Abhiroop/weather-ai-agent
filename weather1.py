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

# 1. Core API endpoint executor
def get_weather(latitude: float, longitude: float):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,wind_speed_10m"
    response = requests.get(url)
    data = response.json()
    return data['current']

# 2. Schema structure rules for validation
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
    # CRITICAL: Initialize history OUTSIDE the loop so it never resets!
    messages = [
        {"role": "system", "content": "You are a helpful assistant. Use tools when the user asks for weather info, otherwise converse normally."}
    ]
    
    print("Continuous Memory-Linked Agent Active! (Type 'exit' to quit)\n")
    
    while True:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("👋 Shutting down the session layout. Good luck on Sunday!")
            break
            
        if not user_input.strip():
            continue
            
        # Append the new prompt into the growing memory stack
        messages.append({"role": "user", "content": user_input})
        
        # Send the complete historical list layout to Groq
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile", 
            messages=messages,
            tools=tools
        )

        assistant_message = completion.choices[0].message
        
        # SCENARIO A: Groq requests tool extraction
        if assistant_message.tool_calls:
            tool_call = assistant_message.tool_calls[0]
            function_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)
            
            # Execute your local Python backend function
            if function_name == "get_weather":
                live_weather = get_weather(
                    latitude=arguments["latitude"],
                    longitude=arguments["longitude"]
                )
                
                # Transform dictionary into a text string for the LLM payload slot
                data_string = f"Temp: {live_weather['temperature_2m']}°C, Wind: {live_weather['wind_speed_10m']} km/h"
                
                # RETRIEVAL BLOCK: Append both components in explicit chronological order
                messages.append(assistant_message) # 1. The Call (Cause)
                messages.append({                   # 2. The Return (Effect)
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": data_string
                })
                
                # Send the entire 4-turn contextual history block back to the model
                final_completion = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=messages
                )
                
                final_answer = final_completion.choices[0].message.content
                print(f"Bot: {final_answer}\n")
                
                # Append final text output so future turns remember what the bot said
                messages.append({"role": "assistant", "content": final_answer})

        # SCENARIO B: Groq returns a standard conversational string
        else:
            chat_answer = assistant_message.content
            print(f"Bot: {chat_answer}\n")
            
            # Save response to history to maintain conversational continuity
            messages.append({"role": "assistant", "content": chat_answer})

if __name__ == "__main__":
    main()
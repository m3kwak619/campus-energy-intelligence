import ollama
from backend.app.api.energy import compare_energy_scenarios

tools = [
    {
        "type": "function",
        "function": {
            "name": "compare_energy_scenarios",
            "description": "Compare annual energy performance across all three solar scenarios.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]

response = ollama.chat(
    model="qwen3:4b",
    think=False,
    messages=[
        {
            "role": "user",
            "content": "Compare all three solar scenarios. You must call the compare_energy_scenarios function to get the actual data."
        }
    ],
    tools=tools
)

print("\n--- MODEL RESPONSE ---")
print("Content:", response.message.content)
print("Tool calls:", response.message.tool_calls)

if response.message.tool_calls:
    print("\n--- TOOL EXECUTION ---")
    result = compare_energy_scenarios()
    print(result)
else:
    print("\nNo tool call was generated.")

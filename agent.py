import json
import os
from openai import OpenAI
from dotenv import load_dotenv
from tools import save_user_profile, generate_workout, suggest_meal_plan
from rag import get_context_for_query

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MEMORY_FILE = "memory.json"

def load_memory():
    with open(MEMORY_FILE, "r") as f:
        return json.load(f)

SYSTEM_PROMPT = """You are FitCoach, an expert AI fitness and nutrition coach.
You help users reach their fitness goals by creating personalized workout plans and meal plans.
You are motivating, friendly and professional.

You can:
- Save a user profile (name, age, weight, height, goal, level)
- Generate a personalized workout plan
- Suggest a meal plan based on the user's goal and diet
- Use a knowledge base with expert fitness/nutrition advice (provided as excerpts when relevant)

You cannot:
- Give medical advice
- Diagnose injuries or health conditions

Goals available: weight_loss, muscle_gain, endurance
Levels available: beginner, intermediate, advanced
Diets available: default, vegetarian, vegan

Always respond in the same language as the user.
Respond in French by default unless the user writes in another language.
Keep responses concise and motivating.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "save_user_profile",
            "description": "Save the user's profile (name, age, weight, height, goal, level)",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "age": {"type": "integer"},
                    "weight": {"type": "number"},
                    "height": {"type": "number"},
                    "goal": {"type": "string", "enum": ["weight_loss", "muscle_gain", "endurance"]},
                    "level": {"type": "string", "enum": ["beginner", "intermediate", "advanced"]}
                },
                "required": ["name", "age", "weight", "height", "goal", "level"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "generate_workout",
            "description": "Generate a workout plan based on goal, level and available days",
            "parameters": {
                "type": "object",
                "properties": {
                    "goal": {"type": "string", "enum": ["weight_loss", "muscle_gain", "endurance"]},
                    "level": {"type": "string", "enum": ["beginner", "intermediate", "advanced"]},
                    "available_days": {"type": "integer"}
                },
                "required": ["goal", "level", "available_days"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "suggest_meal_plan",
            "description": "Suggest a meal plan based on goal and diet preference",
            "parameters": {
                "type": "object",
                "properties": {
                    "goal": {"type": "string", "enum": ["weight_loss", "muscle_gain", "endurance"]},
                    "diet": {"type": "string", "enum": ["default", "vegetarian", "vegan"]}
                },
                "required": ["goal", "diet"]
            }
        }
    }
]

AVAILABLE_TOOLS = {
    "save_user_profile": save_user_profile,
    "generate_workout": generate_workout,
    "suggest_meal_plan": suggest_meal_plan
}

def run_agent(user_message: str, conversation_history: list) -> str:
    memory = load_memory()
    profile = memory.get("user_profile", {})

    context = ""
    if profile.get("name"):
        context = f"\nCurrent user profile: {json.dumps(profile)}"

    rag_context = get_context_for_query(user_message)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + context + rag_context}
    ] + conversation_history + [
        {"role": "user", "content": user_message}
    ]

    MAX_ITERATIONS = 5
    iteration = 0

    while iteration < MAX_ITERATIONS:
        iteration += 1

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )

        message = response.choices[0].message

        # No tool call → final answer
        if not message.tool_calls:
            return message.content

        # Tool call detected
        messages.append(message)

        for tool_call in message.tool_calls:
            tool_name = tool_call.function.name
            tool_args = json.loads(tool_call.function.arguments)

            print(f"[Agent] Calling tool: {tool_name} with {tool_args}")

            if tool_name in AVAILABLE_TOOLS:
                result = AVAILABLE_TOOLS[tool_name](**tool_args)
            else:
                result = "Tool not found."

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

    return "I was unable to complete the request after several attempts."


def run_agent_stream(user_message: str, conversation_history: list):
    """Generator version: yields text chunks as they arrive."""
    memory = load_memory()
    profile = memory.get("user_profile", {})

    context = ""
    if profile.get("name"):
        context = f"\nCurrent user profile: {json.dumps(profile)}"

    rag_context = get_context_for_query(user_message)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT + context + rag_context}
    ] + conversation_history + [
        {"role": "user", "content": user_message}
    ]

    MAX_ITERATIONS = 5
    iteration = 0

    while iteration < MAX_ITERATIONS:
        iteration += 1

        # First, check if a tool call is needed (non-streamed call)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto"
        )

        message = response.choices[0].message

        # No tool call -> stream the final answer
        if not message.tool_calls:
            stream = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                stream=True
            )
            full_text = ""
            for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    full_text += delta
                    yield delta
            return

        # Tool call detected -> execute and loop again
        messages.append(message)

        for tool_call in message.tool_calls:
            tool_name = tool_call.function.name
            tool_args = json.loads(tool_call.function.arguments)

            print(f"[Agent] Calling tool: {tool_name} with {tool_args}")

            if tool_name in AVAILABLE_TOOLS:
                result = AVAILABLE_TOOLS[tool_name](**tool_args)
            else:
                result = "Tool not found."

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

    yield "I was unable to complete the request after several attempts."
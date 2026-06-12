import json
from datetime import datetime

MEMORY_FILE = "memory.json"

def load_memory():
    with open(MEMORY_FILE, "r") as f:
        return json.load(f)

def save_memory(data):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=2)


def save_user_profile(name: str, age: int, weight: float, height: float, goal: str, level: str) -> str:
    """Save the user's profile to memory."""
    memory = load_memory()
    memory["user_profile"] = {
        "name": name,
        "age": age,
        "weight": weight,
        "height": height,
        "goal": goal,
        "level": level
    }
    save_memory(memory)
    return f"Profile saved for {name}!"


def generate_workout(goal: str, level: str, available_days: int) -> str:
    """Generate a workout plan based on user profile."""
    memory = load_memory()
    
    workouts = {
        "weight_loss": {
            "beginner": "3x cardio 30min + 2x full body (squats, push-ups, lunges)",
            "intermediate": "4x cardio 45min + 3x strength training",
            "advanced": "5x HIIT 45min + 3x heavy lifting"
        },
        "muscle_gain": {
            "beginner": "3x full body (squats, bench press, rows)",
            "intermediate": "4x split (chest/back, legs, shoulders/arms)",
            "advanced": "5x PPL (push, pull, legs)"
        },
        "endurance": {
            "beginner": "3x running 20min + 2x cycling",
            "intermediate": "4x running 40min + 1x long run",
            "advanced": "5x running + 1x long run 1h30"
        }
    }

    plan = workouts.get(goal, {}).get(level, "3x full body workout per week")
    
    result = f"Workout plan ({available_days} days/week): {plan}"
    
    # Save to history
    memory["history"].append({
        "date": datetime.now().isoformat(),
        "type": "workout",
        "content": result
    })
    save_memory(memory)
    
    return result


def suggest_meal_plan(goal: str, diet: str) -> str:
    """Suggest a meal plan based on goal and diet preference."""
    memory = load_memory()
    
    meals = {
        "weight_loss": {
            "default": "Breakfast: oats + fruits | Lunch: chicken + veggies + quinoa | Dinner: salmon + salad",
            "vegetarian": "Breakfast: yogurt + fruits | Lunch: lentils + veggies | Dinner: tofu + salad",
            "vegan": "Breakfast: smoothie bowl | Lunch: chickpea curry + rice | Dinner: lentil soup"
        },
        "muscle_gain": {
            "default": "Breakfast: eggs + toast + banana | Lunch: rice + chicken + broccoli | Dinner: pasta + beef + veggies",
            "vegetarian": "Breakfast: eggs + oats | Lunch: paneer + rice | Dinner: eggs + pasta",
            "vegan": "Breakfast: protein smoothie | Lunch: tofu + rice | Dinner: lentils + pasta"
        },
        "endurance": {
            "default": "Breakfast: oats + honey | Lunch: pasta + tuna | Dinner: rice + chicken",
            "vegetarian": "Breakfast: oats + nuts | Lunch: pasta + eggs | Dinner: rice + lentils",
            "vegan": "Breakfast: oats + banana | Lunch: pasta + tofu | Dinner: rice + beans"
        }
    }

    plan = meals.get(goal, {}).get(diet, meals.get(goal, {}).get("default", "Balanced meals 3x per day"))
    
    result = f"Meal plan ({diet} - {goal}): {plan}"
    
    # Save to history
    memory["history"].append({
        "date": datetime.now().isoformat(),
        "type": "meal",
        "content": result
    })
    save_memory(memory)
    
    return result
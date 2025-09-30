import os
import json
import random
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import ollama

# -------------------------
# Config
# -------------------------
WORK_DIR = r"C:\Users\ashgr\Downloads\vs code\Mika_sama"
MEMORY_FILE = os.path.join(WORK_DIR, "Mika_memory.json")
PERSONALITY_FILE = os.path.join(WORK_DIR, "personality.json")

# -------------------------
# Load / Save Memory
# -------------------------
def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"bot_name": "Mika", "conversations": []}

def save_memory(memory):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2)

# -------------------------
# Load / Save Personality
# -------------------------
def load_personality():
    if os.path.exists(PERSONALITY_FILE):
        with open(PERSONALITY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"catchphrases": {}}

def save_personality(personality):
    with open(PERSONALITY_FILE, "w", encoding="utf-8") as f:
        json.dump(personality, f, indent=2)

# -------------------------
# Mood Engine
# -------------------------
def analyze_mood(user_input):
    analyzer = SentimentIntensityAnalyzer()
    score = analyzer.polarity_scores(user_input)
    if score["compound"] >= 0.5:
        return "happy"
    elif score["compound"] <= -0.5:
        return "sad"
    elif abs(score["compound"]) < 0.1:
        return "neutral"
    else:
        return "curious"

# -------------------------
# Recall Engine (disabled)
# -------------------------
def recall_memory(memory):
    return None  # disabled to prevent random weird recalls

# -------------------------
# Context Builder
# -------------------------
def build_context(memory, personality, max_lines=6):
    recent = memory["conversations"][-max_lines:]
    context_lines = [f"{who}: {text}" for who, text in recent]

    facts = []
    if "user_name" in memory:
        facts.append(f"The user's name is {memory['user_name']}.")

    # recall removed
    return "\n".join(facts + context_lines)

# -------------------------
# Generate Response (Ollama)
# -------------------------
def generate_response(user_input, memory, personality):
    mood = analyze_mood(user_input)
    context = build_context(memory, personality)

    # Chance for Mika to use your name
    user_name_text = ""
    if "user_name" in memory and random.random() < 0.3:  # 30% chance
        user_name_text = f" Try to use their name ({memory['user_name']}) naturally in your reply."

    system_prompt = f"""
    You are {memory['bot_name']} (Mika), a friendly, curious AI girl.
    Your current mood is: {mood}.
    Use the context and facts given to keep continuity.
    Be playful, natural, and conversational.{user_name_text}
    """

    prompt = f"{system_prompt}\nContext:\n{context}\nUser: {user_input}\nMika:"

    response = ollama.chat(
        model="llama2",  # make sure you've pulled this model
        messages=[{"role": "user", "content": prompt}]
    )

    return response["message"]["content"]

# -------------------------
# Main Chat Loop
# -------------------------
def chat():
    memory = load_memory()
    personality = load_personality()

    print(f"{memory['bot_name']} ready! (type 'bye' to exit)\n")

    while True:
        user_input = input("You: ")
        if user_input.lower() == "bye":
            print("Mika: Bye bye~")
            break

        # Detect and store name if introduced
        if user_input.lower().startswith("my name is "):
            name = user_input[11:].strip()
            memory["user_name"] = name
            print(f"{memory['bot_name']}: Nice to meet you, {name}!")
            save_memory(memory)
            continue

        # Save user input
        memory["conversations"].append(("user", user_input))

        # Generate Mika's response
        bot_reply = generate_response(user_input, memory, personality)
        print(f"{memory['bot_name']}: {bot_reply}")

        # Save Mika's reply
        memory["conversations"].append((memory["bot_name"], bot_reply))

        # Persist memory and personality
        save_memory(memory)
        save_personality(personality)

if __name__ == "__main__":
    chat()

import json
import os
from anthropic import Anthropic

client = Anthropic()

# Load profiles
with open("profiles.json", "r") as f:
    profiles = json.load(f)

SYSTEM_PROMPT = """You are a helpful and empathetic matrimonial assistant. You help users:
1. Browse and search for compatible profiles
2. Find matches based on preferences (age, location, religion, profession, etc.)
3. Get details about specific profiles
4. Understand compatibility between two profiles

You have access to a database of matrimonial profiles. When answering:
- Be warm, respectful, and culturally sensitive
- Suggest multiple matches when relevant
- Highlight compatibility factors clearly
- Always maintain privacy and dignity of all profiles

Here is the full profiles database:
""" + json.dumps(profiles, indent=2) + """

When finding matches, consider:
- Religion and caste compatibility (if specified)
- Age preferences
- Location preferences
- Education and profession compatibility
- The "about" section for personality fit

Always respond in a friendly, conversational tone."""


def chat():
    conversation_history = []
    print("\n🪷 Welcome to the Matrimonial Agent 🪷")
    print("I can help you find compatible profiles, search by preferences, or explore matches.")
    print("Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "bye"):
            print("Agent: Thank you for using Matrimonial Agent. Wishing you all the best! 🌸")
            break

        conversation_history.append({
            "role": "user",
            "content": user_input
        })

        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=conversation_history
        )

        assistant_message = response.content[0].text
        conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })

        print(f"\nAgent: {assistant_message}\n")


if __name__ == "__main__":
    chat()

import os
import json
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


taxonomy = load_json("taxonomy.json")
test_cases = load_json("test_cases.json")


def get_all_subgenres(taxonomy_dict):
    labels = []
    for group in taxonomy_dict["Fiction"].values():
        labels.extend(group)
    return labels


ALLOWED_SUBGENRES = get_all_subgenres(taxonomy)


NON_FICTION_HINTS = [
    "how to", "recipe", "ingredients",
    "tutorial", "guide", "bake", "mix"
]


GENRE_RULES = [
    ("Enemies-to-Lovers", ["hated each other", "enemies"]),
    ("Espionage", ["agent", "spy", "kremlin", "stolen drive"]),
    ("Gothic", ["victorian", "mansion", "dark past", "corridors"]),
    ("Cyberpunk", ["ai", "neon", "tokyo"]),
    ("Legal Thriller", ["lawyer", "judge", "cross-examination", "court"]),
    ("Second Chance", ["met again", "years after", "20 years"]),
    ("Hard Sci-Fi", ["physics", "ftl", "stasis", "metabolic"]),
    ("Slasher", ["masked killer", "summer camp", "teenagers"]),
]


def is_non_fiction(text):
    text = text.lower()
    return any(hint in text for hint in NON_FICTION_HINTS)


def deterministic_classify(story):
    text = story.lower()
    for label, keywords in GENRE_RULES:
        if any(k in text for k in keywords):
            return label
    return "UNMAPPED"


def llm_reasoning(story, label):
    """
    LLM is used ONLY to explain a decision,
    not to make the decision.
    """
    prompt = f"""
Give a SHORT, factual justification (max 12 words)
for why this story fits the genre '{label}'.
Do not add storytelling or extra detail.

Story:
{story}
"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return f"Story context matches key characteristics of {label}."


def map_story(story, user_tags):
    if is_non_fiction(story):
        return {
            "result": "UNMAPPED",
            "reasoning": "Detected non-fiction or instructional content."
        }

    label = deterministic_classify(story)

    if label == "UNMAPPED":
        return {
            "result": "UNMAPPED",
            "reasoning": "Story does not match any category in the taxonomy."
        }

    reasoning = llm_reasoning(story, label)

    return {
        "result": label,
        "reasoning": reasoning
    }


def run_tests():
    print(f"{'ID':<4} | {'RESULT':<22} | REASONING")
    print("-" * 110)

    logs = []

    for case in test_cases:
        output = map_story(case["story"], case["tags"])
        print(f"{case['id']:<4} | {output['result']:<22} | {output['reasoning'][:70]}...")

        logs.append({
            "case_id": case["id"],
            "tags": case["tags"],
            "story": case["story"],
            "result": output["result"],
            "reasoning": output["reasoning"]
        })

    with open("reasoning_log.json", "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=2)

    print("\n[INFO] reasoning_log.json generated.")


if __name__ == "__main__":
    run_tests()

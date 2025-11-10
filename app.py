import json
from typing import Dict, Any

from pipeline import (
    judge_story,
    orchestrate,
    apply_user_feedback,
)
from utils import yes_no, say
from llm import get_client
from story_types import Metadata, JudgeReport, ArcPlan

MAX_FEEDBACK_ROUNDS = 3

def main():
    try:
        get_client()
    except RuntimeError as e:
        print(f"FATAL ERROR: {e}")
        return

    print("------------------------------------------------")
    print("  Bedtime Story Generator (Ages 5–10)")
    print("  Powered by Agent Pipeline (gpt-3.5-turbo)")
    print("------------------------------------------------")

    user_text = input("Tell me your idea for a bedtime story: ").strip()
    result = orchestrate(user_text)
    
    if result.get("status") in ["invalid", "error"]:
        print("\n--- Info ---")
        print(result["guidance"])
        return

    metadata: Metadata = result.get("metadata", {})
    story: str = result.get("story", "")
    arc: ArcPlan = result.get("arc", {})
    #history = result.get("history", [])
    
    if not story:
        print("\n--- Error ---")
        print("Story generation failed to produce content.")
        return

    print("\n--- Story ---")
    print(story)

    # if history:
    #     last_report: JudgeReport = history[-1]["report"]
    #     print("\n--- Judge Summary (Quality Check) ---")
    #     print(json.dumps(last_report, indent=2))

    # --- 3. User Feedback Loop ---
    rounds = 0
    while rounds < MAX_FEEDBACK_ROUNDS and yes_no("\nWould you like any changes?", default="n"):
        feedback = input("What should I change? ").strip()
        if not feedback:
            print("No feedback provided. Keeping the story as-is.")
            break

        new_story = apply_user_feedback(story, metadata, arc, feedback)
        last_report = judge_story(new_story, metadata)
        story = new_story
        
        print("\n--- Updated Story ---")
        print(story)
        
        # print("\n--- Judge Summary (after your changes) ---")
        # print(json.dumps(last_report, indent=2))

        rounds += 1

    # --- 4. Read Aloud the story ---
    if yes_no("\nWould you like me to read the final story aloud?", default="n"):
        say(story)


if __name__ == "__main__":
    main()
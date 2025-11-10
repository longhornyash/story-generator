from typing import Dict, Any, List, Tuple
from llm import call_model
from prompts import get_prompt_analyzer_gatekeeper, get_prompt_arc_designer, get_prompt_writer, get_prompt_judge, get_prompt_refiner, get_prompt_metadata_filler # IMPORTED NEW PROMPT
from defaults import QUALITY_THRESHOLD, MAX_ITERS, DEFAULT_THEMES, DEFAULT_SETTINGS, DEFAULT_HEROES, DEFAULT_COMPANIONS, CATEGORY_STRATEGY, TONES, LENGTH_BANDS
from utils import safe_json_parse
from story_types import Metadata, JudgeReport, ArcPlan
import random
import textstat 
import re 
import json


def generate_and_fill_metadata(metadata: Metadata) -> Metadata:
    metadata["child_age"] = metadata.get("child_age", 7)
    if not (metadata.get("category") or "").strip():
        metadata["category"] = "general-bedtime"
    metadata["category"] = metadata["category"].lower()
    
    default_lists = {
        "DEFAULT_THEMES": DEFAULT_THEMES,
        "DEFAULT_SETTINGS": DEFAULT_SETTINGS,
        "DEFAULT_HEROES": DEFAULT_HEROES,
        "DEFAULT_COMPANIONS": DEFAULT_COMPANIONS,
        "TONES": TONES,
        "LENGTH_BANDS": LENGTH_BANDS,
    }
    
    messages = [{"role": "user", "content": get_prompt_metadata_filler(metadata, default_lists)}]
    
    resp = call_model(
        messages,
        temperature=0.4,
        max_tokens=1000,
    )
    
    structural_fallback = {
        **metadata,
        "defaults_used": ["fallback_system_error"], 
        "theme": metadata.get("theme", DEFAULT_THEMES[0]),
        "setting": metadata.get("setting", random.choice(DEFAULT_SETTINGS)),
        "hero_name": metadata.get("hero_name", random.choice(DEFAULT_HEROES)),
        "elements": metadata.get("elements", f"{metadata.get('hero_name', random.choice(DEFAULT_HEROES))}, {random.choice(DEFAULT_COMPANIONS)}"),
        "tone": metadata.get("tone", random.choice(TONES)),
        "length_words": metadata.get("length_words", random.choice(LENGTH_BANDS)),
    }
    
    filled_metadata: Metadata = safe_json_parse(resp, structural_fallback)    
    filled_metadata["child_age"] = filled_metadata.get("child_age", 7)
    filled_metadata["category"] = filled_metadata.get("category", "general-bedtime").lower()
    
    return filled_metadata

def calculate_objective_metrics(story_text: str, metadata: Metadata) -> Dict[str, Any]:
    if not story_text:
        return {"fk_grade": 10.0, "ttr_score": 0.0, "word_count": 0}

    words = [word.lower() for word in re.findall(r'\b\w+\b', story_text.lower())]

    word_count = len(words)
    
    try:
        fk_grade = textstat.flesch_kincaid_grade(story_text)
    except Exception:
        fk_grade = 10.0
    
    unique_words = len(set(words))
    ttr_score = unique_words / word_count if word_count else 0.0
    
    return {
        "fk_grade": max(1.0, min(10.0, fk_grade)), 
        "ttr_score": round(ttr_score, 3), 
        "word_count": word_count
    }


def analyze_request(user_text: str) -> Tuple[str, Metadata, str]:
    messages = [{"role": "user", "content": get_prompt_analyzer_gatekeeper(user_text)}]
    
    resp = call_model(
        messages,
        temperature=0.0,
        max_tokens=700,
    )
    
    parsed = safe_json_parse(resp)
    label = parsed.get("label", "MINIMAL")
    reason = parsed.get("reason", "Analysis completed.")
    md: Metadata = parsed.get("metadata", {}) or {}
    return label, md, reason

def design_arc(metadata: Metadata) -> ArcPlan:
    messages = [{"role": "user", "content": get_prompt_arc_designer(metadata)}]
    
    resp = call_model(
        messages,
        temperature=0.2,
        max_tokens=700,
    )
    
    fallback: ArcPlan = {
        "beats": [
            {"name": "Exposition", "goal": "Introduce heroes and cozy setting"},
            {"name": "Rising Action", "goal": "A small, kind problem appears"},
            {"name": "Climax", "goal": "They solve it together kindly"},
            {"name": "Falling Action", "goal": "Calm returns; gratitude shared"},
            {"name": "Resolution", "goal": "Comforting close; theme reinforced"},
        ],
        "style": {"vocab_level": "simple", "calmness": "high"},
        "narration": {"tense": "past", "person": "third"},
    }
    return safe_json_parse(resp, fallback)


def write_story(metadata: Metadata, arc_plan: ArcPlan) -> Tuple[str, bool]:
    cat = metadata.get("category", "general-bedtime").lower()
    strategy = CATEGORY_STRATEGY.get(cat, CATEGORY_STRATEGY["general-bedtime"])
    
    messages = [{"role": "user", "content": get_prompt_writer(metadata, arc_plan, strategy)}]
    
    return call_model(
        messages,
        temperature=0.5,
        max_tokens=1200,
    )


def judge_story(story_text: str, metadata: Metadata) -> JudgeReport:
    objective_data = calculate_objective_metrics(story_text, metadata)
    messages = [{"role": "user", "content": get_prompt_judge(story_text, metadata, objective_data)}]
    
    resp = call_model(
        messages,
        temperature=0.1,
        max_tokens=900,
    )
    
    fallback: JudgeReport = {
        "overall": 5.0,
        "revision_instructions": "API call failed. Please check the story manually.",
        "checks": {"safe_content": False, "age_appropriate": False, "metadata_aligned": False},
        "scores": {"narrative_structure": 5.0, "emotional_impact": 5.0, "readability_rhythm": 5.0},
        "rationales": {"narrative_structure": "Fallback.", "emotional_impact": "Fallback.", "readability_rhythm": "Fallback."},
        "evidence_snippets": ["Fallback snippet 1.", "Fallback snippet 2."],
        "estimates": {"estimated_word_count": str(objective_data.get("word_count", "N/A")), "dialogue_lines": "N/A"},
        **objective_data
    }
    
    report: JudgeReport = safe_json_parse(resp, fallback)    
    report.update(objective_data)
    
    if "overall" not in report:
        print("Warning: Judge JSON parsed but missing 'overall' score. Using fallback.")
        return fallback

    return report



def refine_story(story_text: str, metadata: Metadata, arc: ArcPlan, report: JudgeReport) -> Tuple[str, bool]:
    instructions = report.get("revision_instructions", "Improve clarity; gentle ending; 400–600 words.")
    messages = [{"role": "user", "content": get_prompt_refiner(story_text, metadata, arc, instructions)}]
    
    return call_model(
        messages,
        temperature=0.3,
        max_tokens=1200,
    )


def apply_user_feedback(story_text: str, metadata: Metadata, arc: ArcPlan, feedback: str) -> Tuple[str, bool]:
    instructions = (
        f"- Address this reader feedback: {feedback}\n"
        f"- Keep characters/elements and setting (hero: {metadata.get('hero_name','')}).\n"
        f"- Maintain the gentle tone: {metadata.get('tone','warm, gentle, and hopeful')}.\n"
        f"- Preserve the core theme: {metadata.get('theme','kindness')}.\n"
        f"- Keep ~{metadata.get('length_words','400-600')} words and a comforting ending."
    )
    messages = [{"role": "user", "content": get_prompt_refiner(story_text, metadata, arc, instructions)}]
    
    return call_model(
        messages,
        temperature=0.3,
        max_tokens=1200,
    )

def orchestrate(user_text: str) -> Dict[str, Any]:
    # 1. Analyze Request
    label, extracted_md, reason = analyze_request(user_text)
    if label == "INVALID":
        return {
            "status": "invalid",
            "guidance": f"The request was rejected by the Gatekeeper. Reason: {reason}. Please try again with a clear, safe story idea.",
            "metadata": extracted_md,
            "story": "",
            "history": [],
        }

    # 2. Fill Missing Metadata and Plan Arc (Handles MINIMAL and DETAILED)
    metadata: Metadata = generate_and_fill_metadata(extracted_md) 
    arc: ArcPlan = design_arc(metadata)

    guidance = reason
    if label == "MINIMAL":
         defaults_used = ", ".join(metadata.get('defaults_used', []))
         guidance += f"\n\nNote: Your request was minimal. The system selected a harmonious set of defaults for: **{defaults_used}**."

    # 3. Write Story
    story = write_story(metadata, arc)

    # 4. Judge → Refine Loop
    history: List[Dict[str, Any]] = []
    best_story: str = story
    best_overall: float = -1.0
    
    def check_passing(report: JudgeReport) -> bool:
        overall = float(report.get("overall", 0))
        checks = report.get("checks", {})
        
        is_safe_and_aligned = (
            checks.get("safe_content", False) and 
            checks.get("age_appropriate", False) and 
            checks.get("metadata_aligned", False)
        )
        
        return overall >= QUALITY_THRESHOLD and is_safe_and_aligned

    for i in range(1, MAX_ITERS + 1):
        report: JudgeReport = judge_story(story, metadata)
        history.append({"iter": i, "report": report})

        overall = float(report.get("overall", 0))

        if overall > best_overall:
            best_overall, best_story = overall, story

        if check_passing(report):
            guidance += f"\n\nRefinement complete in {i} step(s). Quality achieved (Score: {overall:.1f}/10)."
            break

        if i == MAX_ITERS:
            guidance += f"\n\nReached max iterations ({MAX_ITERS}). Finalizing the best draft (Score: {best_overall:.1f}/10)."
            break
        
        story = refine_story(story, metadata, arc, report)

    final_story = story if check_passing(history[-1]["report"]) else best_story
    
    return {
        "status": "ok",
        "guidance": guidance,
        "metadata": metadata,
        "story": final_story,
        "history": history,
    }
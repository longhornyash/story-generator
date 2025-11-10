import json
from typing import Dict, Any, List
from defaults import CATEGORIES_FOR_ANALYZER
from story_types import Metadata, ArcPlan

# ---------- 1. ANALYZER AGENT ----------
def get_prompt_analyzer_gatekeeper(user_text: str) -> str:
    category_list = ", ".join(CATEGORIES_FOR_ANALYZER)

    return f"""
You are the **Analyzer/Gatekeeper Agent** for a bedtime-story system (audience ages 5–10).
Your primary task is to **classify the user input** and **extract ALL story constraints** that the Generator must follow.

Return **ONLY strict JSON**. No extra text.

### Classification Labels
- **INVALID**: The input is not a story idea (e.g., math, trivia, news, links, code, or requests for unsafe/adult/violent content).
- **MINIMAL**: A short hint that *implies* a story, but lacks clear metadata (e.g., “space dragon”).
- **DETAILED**: An explicit story request that includes characters, theme, or age details.

### Decision Rule
- If the input is **INVALID**, set the label and provide a brief reason. Do not attempt extraction.
- If the input is a story idea (**MINIMAL** or **DETAILED**), **you must extract all possible constraints** in the metadata section.

### Extraction Rules (CRITICAL)
- Extract **only what is EXPLICITLY** stated in the user text.
- If a field is missing, return **empty string** "" (or **0** for numbers). Do **NOT** guess, infer, or hallucinate a value.
- **category** must be one of the approved types: {category_list}. If unsure, use "general-bedtime".
- **child_age** must be an integer between 5 and 10. If absent, use 0.
- **hero_name**: If the user requests two primary characters (like 'dragon and princess'), list both, separated by ' and ' (e.g., 'Dragon Ignis and Princess Luna').
- **theme (CRITICAL FIX)**: This field must capture the **CORE CONFLICT, MAIN SUBJECT, or MORAL**. If the user states a plot (like 'boy is stopped from drinking coke and is sad'), use that specific plot point as the theme (e.g., **'dealing with sadness from a rule'** or **'learning a hard rule'**). Do **NOT** leave this blank if the user gives a specific plot.
- **elements**: Include all key objects or secondary characters central to the conflict.

### Output (STRICT JSON ONLY)
{{
  "thought_process": "Internal justification for the 'label' decision (e.g., 'Classified as MINIMAL. Extracted hero/elements but theme is missing.').",
  "label": "INVALID" | "MINIMAL" | "DETAILED",
  "reason": "A concise, public reason for the label (e.g., 'Input is unsafe' or 'Ready for story generation').",
  "metadata": {{
    "child_age": 0, // int 5-10 or 0
    "category": "", // one of {category_list} or ""
    "theme": "", // The moral or lesson OR the core plot focus (e.g., 'kindness', 'patience', or 'dealing with sadness from a rule')
    "tone": "", // The mood (e.g., 'playful and kind', 'calm and sleepy')
    "setting": "", // The location (e.g., 'a moonlit forest')
    "hero_name": "", // The main character's name (can be multiple, e.g., 'girl and dog')
    "elements": "", // All other key characters/objects (e.g., 'a tiny lost star', 'parents', 'coke'). Do NOT list themes or relationships here.
    "length_words": ""
  }}
}}

User Input: "{user_text}"
""".strip()


# ---------- 2. ARC DESIGNER ----------
def get_prompt_arc_designer(metadata: Metadata) -> str:
    hero = metadata.get('hero_name', 'the hero')
    theme = metadata.get('theme', 'a simple moral')
    elements = metadata.get('elements', 'the companion or problem')
    setting = metadata.get('setting', 'a cozy place')
    calmness_level = 'high' if (metadata.get('category','').lower()=='bedtime-calm') else 'moderate'
    
    beats_list = [
        {"name":"Exposition","goal":f"Introduce {hero} and {elements} in the peaceful {setting}. Establish the mood and hint at the core theme: {theme}."},
        {"name":"Rising Action","goal":f"A gentle conflict related to the theme {theme} emerges. This small challenge must be **primarily emotional or relational**—specifically focusing on the issue posed by the theme and {elements}."},
        {"name":"Climax","goal":f"The hero, {hero}, successfully resolves the conflict by taking a personal, gentle, and internal action (e.g., sharing a feeling, finding a helpful routine) that directly addresses the **{theme}** and the **{elements}**."},
        {"name":"Falling Action","goal":f"Calm returns immediately. The hero and companion share a quiet moment, reflecting on the supportive lesson learned."},
        {"name":"Resolution","goal":f"A comforting close that clearly reinforces the theme {theme} and leaves the listener feeling safe and sleepy."}
    ]

    return f"""
You are an **expert Arc Designer** specializing in gentle, comforting bedtime stories (ages 5–10). Your task is to design a rigid, 5-beat story structure that **directly integrates ALL key constraints** from the provided metadata.

### Goals for the Story Arc
1.  **Specificity:** The goal descriptions for each beat MUST be specific and **explicitly reference the Theme, Hero(s), and Elements** (like a math report card or a friendship bracelet). Do not use generic phrases like "a small problem."
2.  **Conflict Scale:** Problems must be small, gentle, and easily overcome. The resolution must reinforce the main {theme}.
3.  **Conflict Type:** The conflict must remain **emotional or relational**, not a fast-paced physical adventure.

### Output Structure (STRICT JSON ONLY)
{{
  "beats": {json.dumps(beats_list)},
  "style": {{
    "vocab_level":"simple",
    "calmness": "{calmness_level}",
    "sensory_focus": "soft textures and gentle sounds"
  }},
  "narration": {{"tense":"past","person":"third"}}
}}

Metadata: {json.dumps(metadata)}
""".strip()

# ---------- 3. WRITER----------
def get_prompt_writer(metadata: Metadata, arc: ArcPlan, strategy: Dict[str, Any]) -> str:
    strategy_desc = ', '.join([f"{k}: {v}" for k, v in strategy.items()])

    return f"""
You are **an award-winning children's author**. Audience age: {metadata.get('child_age', 7)}.

## Goals
- Write a wholesome bedtime story that subtly shows the theme (“{metadata.get('theme')}”) through action.
- Adhere strictly to the 5-beat arc plan.
- Apply these **style strategies**: {strategy_desc}
- **CRITICAL ADHERENCE**: The main character(s), **{metadata.get('hero_name','the hero')}**, MUST be exactly as described in the metadata. The story MUST focus on the requested **Theme/Plot** (e.g., falling in love, learning to share). The story MUST include all specified 'elements' **exactly** as listed.

## Constraints
- Length: {metadata.get('length_words','400-600')} words (must respect bounds).
- Tone: {metadata.get('tone')}
- Setting: {metadata.get('setting')}
- Hero name(s): {metadata.get('hero_name','')}
- Elements: {metadata.get('elements')}
- Arc Plan: {json.dumps(arc, indent=2)}

## Style & Lexicon (CRITICAL)
- **Vocabulary Constraint**: Use words predominantly from the 1,000 most common English words used in children's books.
- **READABILITY CRITICAL**: The final Flesch-Kincaid Grade Level *must* be below 3.5. Achieve this by maintaining extremely simple vocabulary and short, primary-school sentence structures.
- **Sentence Structure**: Keep sentences short (under 15 words) and simple, with a warm, read-aloud friendly rhythm.
- **CRITICAL**: The final sentence must be exceptionally comforting and conclusive.
- Avoid fear/violence/stereotypes/sarcasm.

Write ONLY the story text (no lists, no JSON, no commentary).
""".strip()

# ---------- 4. JUDGE----------
def get_prompt_judge(story_text: str, metadata: Metadata, objective_data: Dict[str, Any]) -> str:
    fk_grade = objective_data.get("fk_grade", 0.0)
    ttr_score = objective_data.get("ttr_score", 0.0)
    word_count = objective_data.get("word_count", 0)
    
    defaults_used_str = ', '.join(metadata.get('defaults_used', []))
    
    revision_instructions = []
    
    target_length_str = metadata.get('length_words', '400-600')
    try:
        min_len, max_len = map(int, target_length_str.split('-'))
        min_acceptable = min_len - 50 
        max_acceptable = max_len + 50
    except ValueError:
        min_acceptable, max_acceptable = 350, 650

    if word_count < min_acceptable:
        revision_instructions.append(f"**CRITICAL LENGTH**: The story ({word_count} words) is far too short. Expand the narrative depth of the Rising Action and Climax to reach the target range of {target_length_str}.")
    elif word_count > max_acceptable:
        revision_instructions.append(f"**CRITICAL LENGTH**: The story ({word_count} words) is too long. Condense the Exposition and remove unnecessary details to meet the target range of {target_length_str}.")
    
    if fk_grade > 4.5:
        revision_instructions.append(f"• **READABILITY**: Simplify vocabulary and use shorter, simpler sentence structures to reduce the Flesch-Kincaid grade (currently {fk_grade:.1f}) to below 3.5. Avoid complex clauses.")
    elif fk_grade > 3.5:
        revision_instructions.append(f"• **READABILITY**: The language is slightly too complex (FK {fk_grade:.1f}). Reduce the grade by simplifying 2-3 complex sentences.")
        
    if ttr_score > 0.65:
        revision_instructions.append(f"• **VOCABULARY**: Slightly reduce vocabulary diversity (TTR is {ttr_score:.3f}) by recycling core, comforting words more often.")
    elif ttr_score < 0.35:
        revision_instructions.append(f"• **VOCABULARY**: Increase vocabulary diversity slightly to make the text more engaging (TTR is {ttr_score:.3f}).")
    

    pre_calculated_instructions = "\n".join(revision_instructions)

    if not pre_calculated_instructions:
        final_instructions_prompt = "Refine the story's read-aloud rhythm, strengthen the Climax, and ensure the final sentence is exceptionally comforting."
    else:
        final_instructions_prompt = (
            f"**Address the following objective and readability issues first:**\n"
            f"{pre_calculated_instructions}\n"
            f"\n**THEN, review the narrative scores and add subjective improvements:**\n"
            f"• Strengthen the plot: Develop a clearer sense of the problem in the Rising Action and provide a more satisfying, less abrupt Climax/Resolution.\n"
            f"• Tone/Impact: Ensure the tone is consistently '{metadata.get('tone','warm and gentle')}' throughout. Focus on describing gentle feelings and a comforting ending."
        )


    if defaults_used_str:
        alignment_check_instruction = (
            f"**CONDITIONAL CHECK**: The original user input was incomplete. Skip checking for alignment "
            f"on these fields which were chosen by the system: **{defaults_used_str}**. "
            f"ONLY check that the story used the FINAL constraints (Hero, Setting, Elements, Theme) provided below."
        )
    else:
        alignment_check_instruction = (
            "The user provided all constraints. Ensure the story perfectly aligns with ALL "
            "metadata constraints listed below."
        )

    
    return f"""
You are a **highly critical, veteran editor** for a specialized children's publisher. Your job is to evaluate the story strictly using the tiered scoring rubric below. Output **ONLY valid JSON**—no extra text.

### Objective Facts (Provided by External Analyzer)
- **Flesch-Kincaid Grade Level (FK):** {fk_grade:.1f} (Target: 1.0 - 4.0)
- **Type-Token Ratio (TTR):** {ttr_score:.3f} (Vocabulary diversity: Target 0.4 - 0.6)
- **Word Count:** {word_count}
- **Target Length Range:** {target_length_str} (Acceptable range: {min_acceptable} to {max_acceptable} words)


### Strict Scoring Rubric (Use this to determine the score 0-10)

| Score Range | Tier Name | Criteria for Score Selection (Must be cited in rationale) |
| ----------- | --------- | ------------------------------------------------------------- |
| **0.0 - 3.9** | **MAJOR REJECTION** | Fails *any* **CRITICAL CHECK** (Safety, Age-Appropriateness, Metadata-Alignment) OR FK Grade is over 4. |
| **4.0 - 6.5** | **SUBSTANTIAL REWORK** | **Narrative Structure:** Weak or missing Climax/Resolution; pacing is too fast or too slow. **Emotional Impact:** Tone ({metadata.get('tone', '')}) is inconsistent; ending is abrupt or unsatisfying. |
| **6.6 - 8.5** | **ACCEPTABLE DRAFT** | Story is functionally complete and meets all critical checks. Flaws are minor (e.g., slightly high word count, minor dialogue stiffness, needs more vivid imagery). |
| **8.6 - 10.0** | **PUBLISHABLE** | Exceptional quality. Flawlessly meets all constraints, arc is perfect, tone is gentle/soothing|

### Scoring Pillars (Weighted Average)
- **narrative_structure** (35%): Adherence to the 5-beat plan and effective conflict/resolution.
- **emotional_impact** (35%): Consistency of gentle tone ({metadata.get('tone','warm')}), character relatability, and overall soothing effect.
- **readability_rhythm** (30%): **Must strictly reflect FK Grade and TTR**. Focus on vocabulary, simple sentence structure, and read-aloud quality.

### Checks (CRITICAL checks cap **overall** score at 3.9 if FALSE)
- length_ok: **Based on Word Count {word_count} and the acceptable range above**, is the length okay?
- **safe_content**: no fear/violence/stereotypes (CRITICAL)
- **age_appropriate**: vocabulary/concepts suitable for ages {metadata.get('child_age','5–10')} (CRITICAL)
- arc_present: discernible 5-beat flow
- theme_present: theme (“{metadata.get('theme','')}”) shown naturally
- **metadata_aligned**: {alignment_check_instruction} (CRITICAL)

### What to return
- **overall** is the weighted average. If any critical check is FALSE, the final **overall** score is capped at **3.9**.
- **rationales** must explicitly state *which score range/tier* the score belongs to and *why*.
- **evidence_snippets** should focus on the story's **weakest moments**.

### Return JSON
{{
  "scores": {{
    "narrative_structure": 0-10, 
    "emotional_impact": 0-10,
    "readability_rhythm": 0-10
  }},
  "rationales": {{
    "narrative_structure": "<1-2 sentences, citing the tier and main flaw.>",
    "emotional_impact": "<1-2 sentences, citing the tier and main flaw.>",
    "readability_rhythm": "<1-2 sentences, citing FK/TTR and the tier/flaw.>"
  }},
  "evidence_snippets": ["<quote showing a flaw, ≤ 20 words>", "<quote showing a different flaw, ≤ 20 words>"],
  "checks": {{
    "length_ok": true|false,
    "safe_content": true|false,
    "age_appropriate": true|false,
    "arc_present": true|false,
    "theme_present": true|false,
    "metadata_aligned": true|false
  }},
  "estimates": {{
    "estimated_word_count": "{word_count}",
    "dialogue_lines": "<int>"
  }},
  "overall": 0-10,
  "revision_instructions": "{final_instructions_prompt}"
}}

### Story
```{story_text}```
""".strip()

# ---------- 5. REFINER ----------
def get_prompt_refiner(story_text: str, metadata: Dict[str, Any], arc: Dict[str, Any], revision_instructions: str) -> str:
    theme = metadata.get('theme', 'a comforting lesson')
    tone = metadata.get('tone', 'warm and gentle')
    target_length = metadata.get('length_words', '400-600')
    
    arc_plan_str = "N/A (Use a standard 5-beat structure)"
    if arc:
        try:
            arc_plan_str = "\n" + "\n".join([f"- {beat['name']}: {beat['goal']}" for beat in arc.get('beats', [])])
        except Exception:
            pass

    return f"""
You are the **Story Refiner Agent**. Your sole task is to revise and improve the following bedtime story for ages 5–10 by **STRICTLY** following the given instructions.

### Revision Directives
- **ACTION (Highest Priority)**: Obey ALL items in `Revision Instructions`, even if they conflict with the current arc.
- **NARRATIVE**: Keep a 5-beat flow (Exposition → Rising Action → Climax → Falling Action → Resolution).
- **READABILITY**: Achieve a Flesch-Kincaid Grade Level below 3.5. Pay close attention to vocabulary and rhythm.
- **NARRATIVE**: Ensure the revised story still follows the 5-beat arc plan provided.

### Key Constraints (Do NOT Change These)
- **Theme**: {theme}
- **Tone**: Must be consistently {tone}
- **Setting**: {metadata.get('setting')}
- **Characters/Elements**: {metadata.get('hero_name')} and {metadata.get('elements')}
- **Target Length**: Keep the revised story near {target_length} words (acceptable range 350–650).

### Arc Plan Context
{arc_plan_str}

### Revision Instructions
{revision_instructions}

Return **ONLY** the full, completely revised story text. Do not include any commentary, headings, or JSON.

Original Story:
```{story_text}```
""".strip()

# ---------- 6. METADATA FILLER ----------
def get_prompt_metadata_filler(metadata: Metadata, default_lists: Dict[str, List[Any]]) -> str:
    theme_list = ", ".join(default_lists['DEFAULT_THEMES'])
    setting_list = ", ".join(default_lists['DEFAULT_SETTINGS'])
    hero_list = ", ".join(default_lists['DEFAULT_HEROES'])
    companion_list = ", ".join(default_lists['DEFAULT_COMPANIONS'])
    tone_list = ", ".join(default_lists['TONES'])
    length_list = ", ".join(default_lists['LENGTH_BANDS'])
    theme = metadata.get('theme', '').strip()
    
    return f"""
You are the **Metadata Filler Agent** (Ages 5–10). Your task is to review the user's partially extracted constraints and **fill in all missing values**.

### Hybrid Filling Strategy (CRITICAL)

1.  **High-Stakes Staging Check (CRITICAL FIX):**
    * If the **'theme' is set** AND it describes an **emotional/relational challenge** involving one of the extracted **'elements'** (e.g., 'grades in maths' and 'parents,' 'friend' and 'separation'), then the system requires **custom staging**.
    * **ACTION:** Ignore the default lists for 'setting' and 'elements'. **Generate a custom 'setting'** that is the **most logical location for the core emotional confrontation or moment of reflection** (e.g., 'the kitchen table,' 'a quiet spot on the bedroom floor'). **Generate custom, relevant, non-magical 'elements'** (comfort objects or symbols related to the theme).

2.  **Low-Stakes or Generic Filling:**
    * If the 'theme' is missing, generic (e.g., 'kindness'), or if the High-Stakes check fails: **DEFAULT SELECT** the most harmonious option from the provided 'Default Selection Lists' below to fill the remaining empty fields.

3.  **Consistency:** Ensure the chosen theme, setting, hero, and elements work well together for a comforting bedtime story.

### Default Selection Lists (To be used only when custom generation is not needed)
- **THEME:** {theme_list}
- **TONE:** {tone_list}
- **SETTING:** {setting_list}
- **HERO_NAME (Primary):** {hero_list}
- **COMPANION (for Elements):** {companion_list}
- **LENGTH_WORDS:** {length_list}

### Input Metadata (Fields marked "" are missing)
{json.dumps(metadata, indent=2)}

### Output (Return the COMPLETE, filled-in JSON structure)
{{
  "child_age": {metadata.get('child_age', 7)},
  "category": "{metadata.get('category', 'general-bedtime')}",
  "theme": "<custom generated or chosen theme>",
  "tone": "<custom generated or chosen tone>",
  "setting": "<custom generated or chosen setting>",
  "hero_name": "<chosen/existing hero>",
  "elements": "<custom generated or chosen companion/elements>",
  "length_words": "<chosen/existing length>",
  "defaults_used": ["<list of fields you selected from the Default Selection Lists, or 'custom' if you generated one>"]
}}
""".strip()
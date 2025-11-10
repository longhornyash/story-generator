from typing import TypedDict, Dict, Any, List, Optional

class Metadata(TypedDict, total=False):
    child_age: int
    category: str
    theme: str
    tone: str
    setting: str
    hero_name: str
    elements: str
    length_words: str
    defaults_used: List[str] 

class JudgeReport(TypedDict, total=False):
    scores: Dict[str, float]
    rationales: Dict[str, str]
    evidence_snippets: List[str]
    checks: Dict[str, bool]
    estimates: Dict[str, Any]
    overall: float
    revision_instructions: str
    fk_grade: float
    ttr_score: float
    word_count: int

class ArcPlan(TypedDict, total=False):
    beats: List[Dict[str, str]]
    style: Dict[str, str]
    narration: Dict[str, str]
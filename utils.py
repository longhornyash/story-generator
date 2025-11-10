import json, random, subprocess
from typing import Dict, Any, Optional, Tuple, List
import sys

def safe_json_parse(s: str, fallback: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if not s:
        return fallback if fallback is not None else {}
        
    try:
        return json.loads(s)
    except Exception:
        s = s.strip()
        start, end = s.find("{"), s.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(s[start:end+1])
            except Exception:
                pass
        
        return fallback if fallback is not None else {}


def say(text: str) -> None:
    if sys.platform == "darwin" or sys.platform.startswith("linux"):
        try:
            subprocess.run(["say", text], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass

def yes_no(prompt: str, default: Optional[str] = None) -> bool:
    default_str = (default or "").lower()
    suffix = " [Y/n]" if default_str == "y" else " [y/N]" if default_str == "n" else " [y/n]"
    
    while True:
        ans = input(prompt + suffix + " ").strip().lower()
        if not ans and default:
            ans = default_str
            
        if ans in {"y", "yes"}:
            return True
        if ans in {"n", "no"}:
            return False
            
        print("Please type y or n.")
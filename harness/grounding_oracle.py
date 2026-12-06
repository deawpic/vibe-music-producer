# -*- coding: utf-8 -*-
"""
Music Production Grounding Oracle, Anti-Hallucination & Red-Flag Interceptor
Adapted from HarnessMaster Production Standards for Vibe Music Producer.

Responsibilities:
1. Grounding Whitelist Oracle: verifies Track IDs, Clip IDs, API URLs, and FFprobe audio metrics.
2. Copyright & Impersonation Red-Flag Interceptor: flags artist-name cloning, unauthorized voice cloning,
   and copyrighted melody copying before prompts reach any platform.
3. Secret/Credential Leak Interceptor: detects raw API keys/tokens in prompts or saved files.
4. Anti-Sycophancy & Commercial Rights Discretion Gate: blocks 100% copyright/viral guarantees.
"""

import re
from typing import Any, Dict, List, Optional, Set


SECRET_LEAK_PATTERNS: List[re.Pattern[str]] = [
    re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z\-_]{30,}\b"),
    re.compile(r"\bhf_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\b(?:ELEVENLABS|STABILITY|MINIMAX|MUREKA|BEATOVEN|MUBERT|GEMINI)_API_KEY\s*=\s*['\"]?[A-Za-z0-9_\-]{12,}"),
]

PROHIBITED_GUARANTEES: List[re.Pattern[str]] = [
    re.compile(r"(?:การันตี|รับรอง)(?:ลิขสิทธิ์|ไม่ติดลิขสิทธิ์|ไวรัล|ยอดวิว)?\s*100%", re.IGNORECASE),
    re.compile(r"100%\s*(?:copyright[- ]free|guaranteed\s+viral|guaranteed\s+hit|safe\s+from\s+claims)", re.IGNORECASE),
    re.compile(r"ไม่ติด\s*Content\s*ID\s*แน่นอน\s*100%", re.IGNORECASE),
]

IMPERSONATION_RED_FLAGS: List[re.Pattern[str]] = [
    re.compile(r"\b(?:in\s+the\s+exact\s+voice\s+of|clone\s+the\s+voice\s+of|sound\s+exactly\s+like)\b", re.IGNORECASE),
    re.compile(r"(?:โคลนเสียง|เลียนเสียงเป๊ะ|ก๊อปทำนอง|ก็อปเพลง|คัดลอกเมโลดี้)", re.IGNORECASE),
]

DESTRUCTIVE_OPS_RED_FLAGS: List[re.Pattern[str]] = [
    re.compile(r"\brm\s+-rf\s+/(?:\s|$)"),
    re.compile(r"\bRemove-Item\b.*\bstocks\b.*-Recurse", re.IGNORECASE),
]


class MusicGroundingOracle:
    """
    Guards music production prompts, reports, and track metadata against:
    - Hallucinated Track IDs / unverified metrics
    - Secret leaks
    - Artist impersonation / copyright red flags
    - Unsubstantiated 100% commercial/viral guarantees
    """

    def __init__(self, verified_ids: Optional[Set[str]] = None, cache_instance: Optional[Any] = None):
        self.verified_ids: Set[str] = set(verified_ids or [])
        self.cache = cache_instance

    def register_verified_id(self, identifier: str) -> None:
        cleaned = identifier.strip()
        if cleaned:
            self.verified_ids.add(cleaned)
            if self.cache and hasattr(self.cache, "add_verified_identifier"):
                self.cache.add_verified_identifier(cleaned, source="music_oracle")

    def is_verified_id(self, identifier: str) -> bool:
        cleaned = identifier.strip()
        if cleaned in self.verified_ids:
            return True
        if self.cache and hasattr(self.cache, "get_all_verified_identifiers"):
            return cleaned in self.cache.get_all_verified_identifiers()
        return False

    @classmethod
    def check_red_flags(cls, text: str) -> Dict[str, Any]:
        """Early-exit Red Flag Interceptor for secrets, impersonation, destructive ops, and false guarantees."""
        findings: List[Dict[str, str]] = []

        for pattern in SECRET_LEAK_PATTERNS:
            if pattern.search(text):
                findings.append({
                    "category": "SECRET_LEAK",
                    "severity": "CRITICAL",
                    "action": "BLOCK_AND_ROTATE",
                    "message": "Detected potential raw API key or token. Remove immediately and move to `.env`."
                })

        for pattern in DESTRUCTIVE_OPS_RED_FLAGS:
            if pattern.search(text):
                findings.append({
                    "category": "DESTRUCTIVE_OPERATION",
                    "severity": "CRITICAL",
                    "action": "BLOCK",
                    "message": "Detected destructive command targeting root or read-only `stocks/` folder."
                })

        for pattern in IMPERSONATION_RED_FLAGS:
            if pattern.search(text):
                findings.append({
                    "category": "COPYRIGHT_IMPERSONATION",
                    "severity": "HIGH",
                    "action": "REWRITE_DESCRIPTIVE",
                    "message": "Avoid cloning real artists or copying copyrighted melodies. Describe vocal timbre, era, and instruments instead."
                })

        for pattern in PROHIBITED_GUARANTEES:
            if pattern.search(text):
                findings.append({
                    "category": "DISCRETION_GATE_VIOLATION",
                    "severity": "MEDIUM",
                    "action": "QUALIFY_STATEMENT",
                    "message": "Never guarantee 100% copyright clearance or viral outcomes; reference actual platform plan terms."
                })

        return {
            "passed": len(findings) == 0,
            "critical_block": any(f["severity"] == "CRITICAL" for f in findings),
            "findings": findings,
        }

    @staticmethod
    def validate_style_prompt(prompt: str, max_chars: int = 200) -> Dict[str, Any]:
        """Validates a platform style prompt length and red flags."""
        length = len(prompt)
        red_flags = MusicGroundingOracle.check_red_flags(prompt)
        issues: List[str] = []
        if length > max_chars:
            issues.append(f"Prompt length ({length} chars) exceeds platform limit ({max_chars} chars).")
        if not prompt.strip():
            issues.append("Prompt is empty.")
        for f in red_flags["findings"]:
            issues.append(f"[{f['category']}] {f['message']}")
        return {
            "passed": len(issues) == 0,
            "char_count": length,
            "max_chars": max_chars,
            "remaining_chars": max_chars - length,
            "issues": issues,
        }

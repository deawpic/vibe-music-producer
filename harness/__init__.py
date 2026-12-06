# -*- coding: utf-8 -*-
"""
Vibe Music Producer — Production Harness Core Package
Enforces HarnessMaster Golden Production Standards:
- Mermaid Unicode Guardian (Thai & Non-ASCII safety)
- Markdown-Native Document Exporter & ASCII Ban Auditor (Clean File Gate)
- Tier-0 Dual-Layer Cache (L1 LRU + L2 SQLite WAL + zlib)
- Music Grounding Oracle & Copyright / Red-Flag Interceptor
- Strict Token Optimization & Zero-Test Policy Guardian
"""

from .cache import DualLayerCache
from .document_exporter import audit_document_formatting, detect_ascii_tables_or_diagrams
from .grounding_oracle import MusicGroundingOracle
from .mermaid_guardian import MermaidUnicodeGuardian
from .test_guardian import TestControlGuardian

__all__ = [
    "DualLayerCache",
    "MermaidUnicodeGuardian",
    "MusicGroundingOracle",
    "TestControlGuardian",
    "audit_document_formatting",
    "detect_ascii_tables_or_diagrams",
]

"""Backward-compatible import path; the implementation lives in core.ai_engine."""
from core.ai_engine import investigate, local_investigate

__all__ = ['investigate', 'local_investigate']

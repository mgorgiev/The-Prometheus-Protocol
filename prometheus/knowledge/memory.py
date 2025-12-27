"""Generational Memory - Persistent storage of all generation data."""

import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from .schemas import LifeLog, GenerationMeta, DebateStatement, CouncilDecision


class GenerationalMemory:
    """Manages persistent storage of all generational data.

    This is Layer 3 of the tiered knowledge system. It stores:
    - Complete life logs from each Practitioner
    - Full debate transcripts from the Council
    - Decision records with reasoning
    - Metadata for cross-generational analysis

    Unlike the KB (current knowledge), Memory preserves history.
    """

    DEFAULT_PATH = "data/generations"

    def __init__(self, base_path: str = DEFAULT_PATH):
        """Initialize the memory store.

        Args:
            base_path: Directory where generation data is stored
        """
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _get_generation_dir(self, generation_id: int) -> Path:
        """Get directory for a specific generation."""
        gen_dir = self.base_path / f"gen_{generation_id:03d}"
        gen_dir.mkdir(exist_ok=True)
        return gen_dir

    def save_life_log(self, generation_id: int, life_log: LifeLog) -> Path:
        """Save a Practitioner's life log.

        Args:
            generation_id: Generation number
            life_log: The complete life log

        Returns:
            Path where the log was saved
        """
        gen_dir = self._get_generation_dir(generation_id)
        path = gen_dir / "life_log.json"

        with open(path, "w", encoding="utf-8") as f:
            json.dump(life_log.to_dict(), f, indent=2)

        return path

    def load_life_log(self, generation_id: int) -> Optional[LifeLog]:
        """Load a Practitioner's life log.

        Args:
            generation_id: Generation number

        Returns:
            The life log, or None if not found
        """
        gen_dir = self._get_generation_dir(generation_id)
        path = gen_dir / "life_log.json"

        if not path.exists():
            return None

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return LifeLog.from_dict(data)

    def save_debate_transcript(
        self,
        generation_id: int,
        statements: List[DebateStatement],
        decisions: List[CouncilDecision]
    ) -> Path:
        """Save the council debate transcript.

        Args:
            generation_id: Generation number
            statements: All debate statements
            decisions: All decisions made

        Returns:
            Path where the transcript was saved
        """
        gen_dir = self._get_generation_dir(generation_id)
        path = gen_dir / "debate_transcript.json"

        data = {
            "generation": generation_id,
            "timestamp": datetime.now().isoformat(),
            "statements": [s.to_dict() for s in statements],
            "decisions": [d.to_dict() for d in decisions],
        }

        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        return path

    def load_debate_transcript(self, generation_id: int) -> Optional[Dict[str, Any]]:
        """Load the council debate transcript.

        Args:
            generation_id: Generation number

        Returns:
            The transcript data, or None if not found
        """
        gen_dir = self._get_generation_dir(generation_id)
        path = gen_dir / "debate_transcript.json"

        if not path.exists():
            return None

        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_meta(self, meta: GenerationMeta) -> Path:
        """Save generation metadata.

        Args:
            meta: Generation metadata

        Returns:
            Path where the metadata was saved
        """
        gen_dir = self._get_generation_dir(meta.generation_id)
        path = gen_dir / "meta.json"

        with open(path, "w", encoding="utf-8") as f:
            json.dump(meta.to_dict(), f, indent=2)

        return path

    def load_meta(self, generation_id: int) -> Optional[GenerationMeta]:
        """Load generation metadata.

        Args:
            generation_id: Generation number

        Returns:
            The metadata, or None if not found
        """
        gen_dir = self._get_generation_dir(generation_id)
        path = gen_dir / "meta.json"

        if not path.exists():
            return None

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return GenerationMeta.from_dict(data)

    def get_all_generations(self) -> List[int]:
        """Get list of all generation IDs with data."""
        generations = []
        for gen_dir in self.base_path.glob("gen_*"):
            if gen_dir.is_dir():
                try:
                    gen_id = int(gen_dir.name.split("_")[1])
                    generations.append(gen_id)
                except (ValueError, IndexError):
                    continue
        return sorted(generations)

    def get_latest_generation(self) -> int:
        """Get the latest generation number."""
        generations = self.get_all_generations()
        return max(generations) if generations else 0

    def get_recent_memories(self, n: int = 3) -> List[Dict[str, Any]]:
        """Get the last N generations of memories.

        Args:
            n: Number of recent generations to retrieve

        Returns:
            List of memory dictionaries with life_log, debate, and meta
        """
        generations = self.get_all_generations()
        recent_ids = sorted(generations, reverse=True)[:n]

        memories = []
        for gen_id in recent_ids:
            memory = {
                "generation_id": gen_id,
                "life_log": self.load_life_log(gen_id),
                "debate": self.load_debate_transcript(gen_id),
                "meta": self.load_meta(gen_id),
            }
            memories.append(memory)

        return memories

    def get_all_outcomes(self) -> List[Dict[str, Any]]:
        """Get outcomes from all generations for analysis.

        Returns:
            List of outcome summaries
        """
        outcomes = []
        for gen_id in self.get_all_generations():
            meta = self.load_meta(gen_id)
            if meta:
                outcomes.append({
                    "generation": gen_id,
                    "outcome": meta.outcome,
                    "total_reward": meta.total_reward,
                    "discoveries": meta.discoveries,
                    "deaths": meta.deaths,
                })
        return outcomes

    def get_death_causes(self) -> Dict[str, int]:
        """Get count of each death cause across all generations.

        Returns:
            Dictionary mapping death cause to count
        """
        causes: Dict[str, int] = {}
        for gen_id in self.get_all_generations():
            life_log = self.load_life_log(gen_id)
            if life_log and life_log.outcome == "death" and life_log.death_cause:
                cause = life_log.death_cause
                causes[cause] = causes.get(cause, 0) + 1
        return causes

    def get_discovery_timeline(self) -> List[Dict[str, Any]]:
        """Get timeline of discoveries across generations.

        Returns:
            List of discoveries with generation info
        """
        timeline = []
        for gen_id in self.get_all_generations():
            meta = self.load_meta(gen_id)
            if meta and meta.discoveries:
                for discovery in meta.discoveries:
                    timeline.append({
                        "generation": gen_id,
                        "discovery": discovery,
                    })
        return timeline

    def search_last_words(self, keyword: str) -> List[Dict[str, Any]]:
        """Search for keywords in practitioners' final thoughts.

        Args:
            keyword: Keyword to search for

        Returns:
            List of matching entries
        """
        matches = []
        keyword_lower = keyword.lower()

        for gen_id in self.get_all_generations():
            life_log = self.load_life_log(gen_id)
            if life_log and life_log.final_thoughts:
                if keyword_lower in life_log.final_thoughts.lower():
                    matches.append({
                        "generation": gen_id,
                        "outcome": life_log.outcome,
                        "final_thoughts": life_log.final_thoughts,
                    })

        return matches

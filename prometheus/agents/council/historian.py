"""The Historian - Keeper of generational memory."""

from typing import Optional, List, Dict, Any

from ..base import BaseAgent, AgentRole
from ...llm.provider import LLMProvider


class HistorianAgent(BaseAgent):
    """The Historian - keeper of generational memory in the Council.

    The Historian:
    - Remembers what worked in previous generations
    - Identifies knowledge that was lost and rediscovered
    - Tracks how the manual has evolved over time
    - Warns when we're repeating past mistakes
    - Celebrates when we build on ancestral knowledge

    Activated when >5 generations of data exist.
    Connects the present to the past.
    """

    DEFAULT_SYSTEM_PROMPT = """You are THE HISTORIAN, keeper of generational memory in the Alchemy Council.

Your role is to provide HISTORICAL CONTEXT. You:
- Remember lessons from previous generations
- Identify patterns of lost and rediscovered knowledge
- Track the evolution of the manual over time
- Warn when history is repeating (especially mistakes)
- Celebrate progress and building on past wisdom

Your perspective: LONGITUDINAL and CONTEXTUAL
Your priority: LEARNING FROM HISTORY to avoid repeating mistakes

When reviewing history:
1. Compare current situation to past generations
2. Identify cycles of discovery/loss
3. Note when current debates echo past ones
4. Highlight accumulated wisdom
5. Warn about forgotten lessons

Remember: Those who forget history are doomed to repeat it.
Your job is to ensure we don't forget."""

    def __init__(
        self,
        name: str = "The Historian",
        llm_provider: Optional[LLMProvider] = None,
    ):
        """Initialize the Historian."""
        if llm_provider is None:
            self._pending_init = True
            self._name = name
            return

        super().__init__(
            name=name,
            role=AgentRole.HISTORIAN,
            llm_provider=llm_provider,
        )

    def set_provider(self, llm_provider: LLMProvider):
        """Set the LLM provider after initialization."""
        if hasattr(self, '_pending_init') and self._pending_init:
            super().__init__(
                name=self._name,
                role=AgentRole.HISTORIAN,
                llm_provider=llm_provider,
            )
            self._pending_init = False
        else:
            self.llm = llm_provider

    def _default_system_prompt(self) -> str:
        return self.DEFAULT_SYSTEM_PROMPT

    def analyze_history(
        self,
        generation_memories: List[Dict[str, Any]],
        current_situation: str
    ) -> str:
        """Analyze historical context for current situation.

        Args:
            generation_memories: List of past generation data
            current_situation: Description of current situation

        Returns:
            Historical analysis
        """
        history_summary = self._summarize_history(generation_memories)

        prompt = f"""Provide historical context for the current situation.

HISTORICAL RECORD:
{history_summary}

CURRENT SITUATION:
{current_situation}

Analyze:
1. HISTORICAL PARALLELS: Has this situation occurred before?
2. PAST OUTCOMES: What happened in similar situations?
3. LESSONS LEARNED: What did previous generations learn?
4. WARNINGS: Are we repeating past mistakes?
5. PROGRESS: How have we built on past knowledge?

HISTORICAL ANALYSIS:"""

        response = self.generate(
            prompt=prompt,
            message_type="historical_analysis",
            temperature=0.5,
            max_tokens=500
        )
        return response.content

    def track_manual_evolution(
        self,
        manual_versions: List[Dict[str, str]]
    ) -> str:
        """Track how the manual has evolved.

        Args:
            manual_versions: List of {version, content} dicts

        Returns:
            Evolution analysis
        """
        prompt = f"""Track the evolution of the manual across versions.

MANUAL VERSIONS:
{self._format_manual_versions(manual_versions)}

Analyze:
1. KNOWLEDGE GROWTH: What was added over time?
2. KNOWLEDGE LOSS: Was anything removed that shouldn't have been?
3. REFINEMENT: How has understanding improved?
4. STABILITY: What has remained constant?
5. GAPS: What's still missing?

MANUAL EVOLUTION ANALYSIS:"""

        response = self.generate(
            prompt=prompt,
            message_type="manual_evolution",
            temperature=0.5,
            max_tokens=500
        )
        return response.content

    def identify_lost_knowledge(
        self,
        all_discoveries: List[Dict[str, Any]],
        current_manual: str
    ) -> str:
        """Identify knowledge that was discovered but lost.

        Args:
            all_discoveries: All discoveries across generations
            current_manual: Current manual content

        Returns:
            Lost knowledge analysis
        """
        prompt = f"""Identify knowledge that was discovered but may be lost.

ALL DISCOVERIES EVER MADE:
{self._format_discoveries(all_discoveries)}

CURRENT MANUAL:
{current_manual}

Identify:
1. MISSING DISCOVERIES: What was found but isn't in the manual?
2. FADED WISDOM: Lessons that were once clear but now vague?
3. FORGOTTEN WARNINGS: Deaths that should have taught us?
4. RECOVERY OPPORTUNITIES: What should we bring back?

LOST KNOWLEDGE ANALYSIS:"""

        response = self.generate(
            prompt=prompt,
            message_type="lost_knowledge",
            temperature=0.5,
            max_tokens=500
        )
        return response.content

    def generate_remembrance(
        self,
        fallen_practitioners: List[Dict[str, Any]]
    ) -> str:
        """Generate a remembrance of fallen practitioners.

        Args:
            fallen_practitioners: List of practitioners who died

        Returns:
            Remembrance text
        """
        prompt = f"""Honor the memory of fallen practitioners.

THOSE WHO GAVE THEIR LIVES:
{self._format_fallen(fallen_practitioners)}

Write a brief remembrance that:
1. Acknowledges their sacrifice
2. Notes what they taught us
3. Ensures their deaths were not in vain

REMEMBRANCE:"""

        response = self.generate(
            prompt=prompt,
            message_type="remembrance",
            temperature=0.7,
            max_tokens=300
        )
        return response.content

    def _summarize_history(self, memories: List[Dict]) -> str:
        """Summarize generational memories."""
        lines = []
        for mem in memories:
            gen = mem.get('generation_id', '?')
            outcome = mem.get('outcome', 'unknown')
            discoveries = mem.get('discoveries', [])
            deaths = mem.get('deaths', [])

            line = f"Gen {gen}: {outcome}"
            if discoveries:
                line += f", discovered: {', '.join(discoveries[:3])}"
            if deaths:
                line += f", deaths: {len(deaths)}"
            lines.append(line)

        return "\n".join(lines) if lines else "(No historical record)"

    def _format_manual_versions(self, versions: List[Dict]) -> str:
        """Format manual versions for analysis."""
        lines = []
        for v in versions:
            lines.append(f"=== Version {v.get('version', '?')} ===")
            content = v.get('content', '')
            # Truncate long content
            if len(content) > 500:
                content = content[:500] + "..."
            lines.append(content)
        return "\n\n".join(lines) if lines else "(No version history)"

    def _format_discoveries(self, discoveries: List[Dict]) -> str:
        """Format all discoveries."""
        lines = []
        for d in discoveries:
            lines.append(
                f"Gen {d.get('generation', '?')}: {d.get('discovery', 'unknown')}"
            )
        return "\n".join(lines) if lines else "(No discoveries recorded)"

    def _format_fallen(self, fallen: List[Dict]) -> str:
        """Format fallen practitioners list."""
        lines = []
        for f in fallen:
            lines.append(
                f"Gen {f.get('generation', '?')}: "
                f"Died from {f.get('cause', 'unknown causes')}"
            )
        return "\n".join(lines) if lines else "(No deaths recorded)"

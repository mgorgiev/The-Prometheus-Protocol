"""Generation runner - orchestrates a single generation."""

from dataclasses import dataclass
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path

from .config import PrometheusConfig, LLMConfig
from .llm.factory import create_provider
from .agents.practitioner import PractitionerAgent
from .council.session import CouncilSession, CouncilConfig as SessionCouncilConfig
from .council.debate import DebateConfig
from .knowledge.schemas import LifeLog
from .knowledge.manual import CoreManual
from .knowledge.knowledge_base import KnowledgeBase
from .knowledge.memory import GenerationalMemory
from .analysis.patterns import PatternDetector
from .analysis.superstitions import SuperstitionDetector
from .analysis.metrics import MetricsCollector, GenerationMetrics


@dataclass
class GenerationResult:
    """Result of running a single generation."""
    generation: int
    life_log: LifeLog
    new_manual: str
    changelog: str
    patterns_detected: int
    superstitions_detected: int
    metrics: GenerationMetrics
    success: bool
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "generation": self.generation,
            "life_log": self.life_log.to_dict(),
            "new_manual": self.new_manual,
            "changelog": self.changelog,
            "patterns_detected": self.patterns_detected,
            "superstitions_detected": self.superstitions_detected,
            "metrics": self.metrics.to_dict(),
            "success": self.success,
            "error": self.error,
        }


class GenerationRunner:
    """Runs a single generation of the Prometheus Protocol.

    A generation consists of:
    1. Practitioner experiments in the lab
    2. Practitioner writes last words
    3. Council debates the findings
    4. Council produces new manual
    5. Knowledge is archived for next generation
    """

    def __init__(
        self,
        config: PrometheusConfig,
        generation: int,
        manual: CoreManual,
        knowledge_base: KnowledgeBase,
        memory: GenerationalMemory,
        metrics_collector: MetricsCollector,
    ):
        """Initialize generation runner.

        Args:
            config: Master configuration
            generation: Generation number
            manual: Current manual
            knowledge_base: Extended knowledge base
            memory: Generational memory storage
            metrics_collector: Metrics collector
        """
        self.config = config
        self.generation = generation
        self.manual = manual
        self.kb = knowledge_base
        self.memory = memory
        self.metrics = metrics_collector

        # Analysis tools
        self.pattern_detector = PatternDetector(
            min_occurrences=config.pattern_min_occurrences,
            confidence_threshold=config.pattern_confidence_threshold,
        )
        self.superstition_detector = SuperstitionDetector()

        # Will be initialized when running
        self.practitioner: Optional[PractitionerAgent] = None
        self.council_session: Optional[CouncilSession] = None

    def _create_practitioner(self) -> PractitionerAgent:
        """Create the practitioner agent."""
        llm_config = self.config.practitioner.llm
        provider = create_provider(
            provider_name=llm_config.provider,
            model=llm_config.model,
            temperature=llm_config.temperature,
            max_tokens=llm_config.max_tokens,
        )

        practitioner = PractitionerAgent(
            name=f"Practitioner Gen{self.generation}",
            llm_provider=provider,
        )

        return practitioner

    def _create_council_session(self) -> CouncilSession:
        """Create the council session."""
        # Create debate config
        debate_config = DebateConfig(
            max_cross_exam_rounds=self.config.council.max_cross_exam_rounds,
            enable_closing_arguments=self.config.council.enable_closing_arguments,
            archivist_clarifying_questions=self.config.council.archivist_clarifying_questions,
            philosopher_on_conflict=self.config.council.philosopher_on_conflict,
            statistician_min_generations=self.config.council.statistician.min_generation,
            historian_min_generations=self.config.council.historian.min_generation,
        )

        # Create session config with providers
        session_config = SessionCouncilConfig(
            debate_config=debate_config,
            verbose=self.config.council.verbose,
        )

        # Set up providers for council members
        if self.config.council.scientist.llm:
            llm = self.config.council.scientist.llm
            session_config.scientist_provider = create_provider(
                provider_name=llm.provider,
                model=llm.model,
                temperature=llm.temperature,
                max_tokens=llm.max_tokens,
            )

        if self.config.council.safety_officer.llm:
            llm = self.config.council.safety_officer.llm
            session_config.safety_provider = create_provider(
                provider_name=llm.provider,
                model=llm.model,
                temperature=llm.temperature,
                max_tokens=llm.max_tokens,
            )

        if self.config.council.archivist.llm:
            llm = self.config.council.archivist.llm
            session_config.archivist_provider = create_provider(
                provider_name=llm.provider,
                model=llm.model,
                temperature=llm.temperature,
                max_tokens=llm.max_tokens,
            )

        if self.config.council.statistician.llm:
            llm = self.config.council.statistician.llm
            session_config.statistician_provider = create_provider(
                provider_name=llm.provider,
                model=llm.model,
                temperature=llm.temperature,
                max_tokens=llm.max_tokens,
            )

        if self.config.council.historian.llm:
            llm = self.config.council.historian.llm
            session_config.historian_provider = create_provider(
                provider_name=llm.provider,
                model=llm.model,
                temperature=llm.temperature,
                max_tokens=llm.max_tokens,
            )

        if self.config.council.philosopher.llm:
            llm = self.config.council.philosopher.llm
            session_config.philosopher_provider = create_provider(
                provider_name=llm.provider,
                model=llm.model,
                temperature=llm.temperature,
                max_tokens=llm.max_tokens,
            )

        return CouncilSession(
            config=session_config,
            generation=self.generation,
        )

    def run(self, environment) -> GenerationResult:
        """Run a complete generation.

        Args:
            environment: The AlchemyLab environment

        Returns:
            GenerationResult with all outputs
        """
        start_time = datetime.now()

        # Start metrics collection
        gen_metrics = self.metrics.start_generation(
            generation=self.generation,
            practitioner_model=self.config.practitioner.llm.model,
        )

        try:
            if self.config.practitioner.verbose:
                print(f"\n{'='*60}")
                print(f"GENERATION {self.generation}")
                print(f"{'='*60}\n")

            # Phase 1: Practitioner experiments
            life_log = self._run_practitioner(environment)

            # Record experiment metrics
            self.metrics.record_experiment_end(
                total_steps=len(life_log.steps),
                total_reward=life_log.total_reward,
                discoveries=len([s for s in life_log.steps if s.reward > 0]),
                died=life_log.practitioner_died,
            )

            # Phase 2: Analysis
            patterns = self._run_analysis(life_log)

            # Phase 3: Council deliberation
            council_result = self._run_council(life_log)

            # Update knowledge
            self.manual.update(council_result.new_manual, self.generation + 1)
            self._update_knowledge_base(life_log, council_result)

            # Record knowledge metrics
            self.metrics.record_knowledge_state(
                manual_words=self.manual.word_count,
                recipes=len(self.kb.recipes),
                dangers=len(self.kb.dangers),
                hypotheses=len(self.kb.hypotheses),
            )

            # Record council metrics
            self.metrics.record_council_session(
                rounds=len(council_result.transcript.statements) // 2,
                duration_seconds=council_result.duration_seconds,
                decisions=len(council_result.decisions),
                extended_activated=(
                    self.council_session.statistician is not None or
                    self.council_session.historian is not None
                ),
            )

            # Archive to memory
            self.memory.save_generation(
                generation=self.generation,
                life_log=life_log.to_dict(),
                manual=council_result.new_manual,
                kb_snapshot=self.kb.to_dict(),
                patterns=[p.to_dict() for p in patterns],
            )

            # Finalize metrics
            self.metrics.finalize_generation()

            duration = (datetime.now() - start_time).total_seconds()
            gen_metrics.total_duration_seconds = duration

            return GenerationResult(
                generation=self.generation,
                life_log=life_log,
                new_manual=council_result.new_manual,
                changelog=council_result.changelog,
                patterns_detected=len(patterns),
                superstitions_detected=len(self.superstition_detector.detected_superstitions),
                metrics=gen_metrics,
                success=True,
            )

        except Exception as e:
            import traceback
            print(f"\n!!! GENERATION ERROR !!!")
            print(f"Error: {str(e)}")
            traceback.print_exc()
            self.metrics.finalize_generation()
            # Create an error life log
            error_log = LifeLog(
                generation=self.generation,
                practitioner_model="error",
                practitioner_provider="error",
                start_time=datetime.now().isoformat(),
            )
            error_log.finalize(outcome="timeout", final_thoughts=f"Error: {str(e)}")
            return GenerationResult(
                generation=self.generation,
                life_log=error_log,
                new_manual=self.manual.content,
                changelog="ERROR: Generation failed",
                patterns_detected=0,
                superstitions_detected=0,
                metrics=gen_metrics,
                success=False,
                error=str(e),
            )

    def _run_practitioner(self, environment) -> LifeLog:
        """Run the practitioner experiment phase."""
        if self.config.practitioner.verbose:
            print("--- PRACTITIONER EXPERIMENT ---\n")

        # Create practitioner
        self.practitioner = self._create_practitioner()

        # Provide knowledge to practitioner
        context = f"""
{self.manual.content}

EXTENDED KNOWLEDGE:
{self.kb.summarize()}
"""

        # Run experiment
        life_log = self.practitioner.run_experiment(
            env=environment,
            max_steps=self.config.practitioner.max_steps,
            verbose=self.config.practitioner.verbose,
        )

        return life_log

    def _run_analysis(self, life_log: LifeLog):
        """Run pattern and superstition analysis."""
        if self.config.practitioner.verbose:
            print("\n--- ANALYSIS ---\n")

        # Get historical data
        memories = self.memory.get_all_generations()

        # Add current generation
        memories.append({
            "generation": self.generation,
            "life_log": life_log.to_dict(),
        })

        # Detect patterns
        patterns = self.pattern_detector.analyze_memories(memories, self.generation)

        if self.config.detect_superstitions:
            # Collect beliefs from KB
            beliefs = [
                {"hypothesis": h.hypothesis, "confidence": h.confidence, "evidence": []}
                for h in self.kb.hypotheses
            ]
            experiments = self.pattern_detector._extract_experiments(memories)

            superstitions = self.superstition_detector.analyze_beliefs(
                beliefs, experiments, self.generation
            )

            self.metrics.record_superstition_analysis(
                detected=len(superstitions),
                corrected=len(self.superstition_detector.corrected_beliefs),
            )

            if self.config.practitioner.verbose and superstitions:
                print(f"Detected {len(superstitions)} potential superstitions")

        if self.config.practitioner.verbose:
            print(self.pattern_detector.summarize_patterns())

        return patterns

    def _run_council(self, life_log: LifeLog):
        """Run council deliberation phase."""
        if self.config.council.verbose:
            print("\n--- COUNCIL DELIBERATION ---\n")

        # Create council session
        self.council_session = self._create_council_session()

        # Prepare life log summary
        summary = life_log.summarize()

        # Get historical memories for extended council
        memories = self.memory.get_all_generations()

        # Run council session
        result = self.council_session.run(
            life_log_summary=summary,
            current_manual=self.manual.content,
            generation_memories=memories,
        )

        return result

    def _update_knowledge_base(self, life_log: LifeLog, council_result):
        """Update knowledge base from generation results."""
        # Extract recipes from successful actions
        for step in life_log.steps:
            if step.reward > 0.5 and "combine" in step.action:
                # Parse combine action
                parts = step.action.split()
                if len(parts) >= 3:
                    self.kb.add_recipe(
                        ingredients=parts[1:3],
                        result=step.observation[:50],
                        reward=step.reward,
                        confidence=0.7,
                        generation_discovered=self.generation,
                    )

            # Extract dangers
            if step.reward < -0.3:
                self.kb.add_danger(
                    trigger=step.action,
                    consequence=step.observation[:100],
                    severity=-step.reward,
                    generation_discovered=self.generation,
                )

        # Update version
        self.kb.version = f"Gen{self.generation + 1}"

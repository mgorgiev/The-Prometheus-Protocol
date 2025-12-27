"""Main orchestrator - runs the complete Prometheus Protocol."""

from typing import Optional, List, Callable
from pathlib import Path
from datetime import datetime
import json

from .config import PrometheusConfig, create_default_config
from .generation import GenerationRunner, GenerationResult
from .knowledge.manual import CoreManual
from .knowledge.knowledge_base import KnowledgeBase
from .knowledge.memory import GenerationalMemory
from .analysis.metrics import MetricsCollector
from .analysis.patterns import PatternDetector
from .analysis.superstitions import SuperstitionDetector


class PrometheusOrchestrator:
    """Main orchestrator for The Prometheus Protocol.

    Manages the complete multi-generational experiment:
    - Initializes knowledge systems
    - Runs each generation
    - Tracks progress and metrics
    - Saves state for resumption
    """

    def __init__(
        self,
        config: Optional[PrometheusConfig] = None,
        initial_manual: Optional[str] = None,
        data_path: Optional[str] = None,
    ):
        """Initialize the orchestrator.

        Args:
            config: Configuration (uses default if None)
            initial_manual: Starting manual text
            data_path: Path for saving data
        """
        self.config = config or create_default_config()
        self.data_path = Path(data_path or self.config.knowledge.memory_storage_path)
        self.data_path.mkdir(parents=True, exist_ok=True)

        # Initialize knowledge systems
        manual_path = str(self.data_path / "manuals")
        self.manual = CoreManual(base_path=manual_path)

        # Load or create initial manual
        if self.manual.get_latest_version() == 0:
            # No manual exists, create initial
            initial_content = initial_manual or self._load_initial_manual()
            self.manual._content = initial_content
            self.manual.save()
        else:
            self.manual.load()

        kb_path = str(self.data_path / "knowledge_base.json")
        self.kb = KnowledgeBase(path=kb_path)
        self.memory = GenerationalMemory(str(self.data_path / "generations"))
        self.metrics = MetricsCollector()

        # State
        self.current_generation = 1
        self.results: List[GenerationResult] = []
        self.is_running = False

        # Callbacks
        self._generation_callback: Optional[Callable[[GenerationResult], None]] = None

    def _load_initial_manual(self) -> str:
        """Load the initial manual from file."""
        manual_path = Path(__file__).parent / "initial_manual.md"
        if manual_path.exists():
            return manual_path.read_text()

        # Fallback minimal manual
        return """# The Alchemist's Manual - Generation 1

You are an alchemist. Explore the laboratory carefully.

Basic actions: look, take [item], combine [item1] [item2], heat [level]

Document your discoveries for future generations.

May your experiments bring enlightenment."""

    def on_generation_complete(self, callback: Callable[[GenerationResult], None]):
        """Register a callback for generation completion.

        Args:
            callback: Function called after each generation
        """
        self._generation_callback = callback

    def run(
        self,
        environment,
        num_generations: Optional[int] = None,
        start_generation: int = 1,
        verbose: bool = True,
    ) -> List[GenerationResult]:
        """Run the complete Prometheus Protocol.

        Args:
            environment: The AlchemyLab environment
            num_generations: Number of generations (uses config if None)
            start_generation: Starting generation number
            verbose: Print progress

        Returns:
            List of GenerationResults
        """
        num_gens = num_generations or self.config.max_generations
        self.current_generation = start_generation
        self.is_running = True
        self.results.clear()

        if verbose:
            print("\n" + "=" * 70)
            print("THE PROMETHEUS PROTOCOL")
            print("=" * 70)
            print(f"Running {num_gens} generations starting from {start_generation}")
            print("=" * 70 + "\n")

        start_time = datetime.now()

        for gen in range(start_generation, start_generation + num_gens):
            if not self.is_running:
                if verbose:
                    print("\nProtocol interrupted.")
                break

            self.current_generation = gen

            # Reset environment
            environment.reset()

            # Run generation
            result = self._run_generation(environment, gen)
            self.results.append(result)

            # Call callback if registered
            if self._generation_callback:
                self._generation_callback(result)

            # Auto-save
            if self.config.auto_save and gen % self.config.save_interval == 0:
                self.save_state()

            if verbose:
                self._print_generation_summary(result)

        total_time = (datetime.now() - start_time).total_seconds()

        if verbose:
            self._print_final_report(total_time)

        self.is_running = False
        return self.results

    def _run_generation(self, environment, generation: int) -> GenerationResult:
        """Run a single generation."""
        runner = GenerationRunner(
            config=self.config,
            generation=generation,
            manual=self.manual,
            knowledge_base=self.kb,
            memory=self.memory,
            metrics_collector=self.metrics,
        )

        return runner.run(environment)

    def _print_generation_summary(self, result: GenerationResult):
        """Print summary after a generation."""
        print(f"\n{'-' * 50}")
        print(f"Generation {result.generation} Complete")
        print(f"{'-' * 50}")
        print(f"  Reward: {result.life_log.total_reward:.2f}")
        print(f"  Steps: {len(result.life_log.steps)}")
        print(f"  Patterns: {result.patterns_detected}")
        print(f"  Superstitions: {result.superstitions_detected}")
        if result.life_log.practitioner_died:
            print(f"  Status: DIED")
        else:
            print(f"  Status: Survived")
        print(f"{'-' * 50}\n")

    def _print_final_report(self, total_time: float):
        """Print final report after all generations."""
        print("\n" + "=" * 70)
        print("PROMETHEUS PROTOCOL - FINAL REPORT")
        print("=" * 70)
        print(self.metrics.format_report())
        print(f"\nTotal Runtime: {total_time:.1f} seconds")
        print("=" * 70)

    def stop(self):
        """Stop the running protocol."""
        self.is_running = False

    def save_state(self, path: Optional[str] = None):
        """Save current state to disk.

        Args:
            path: Override save path
        """
        save_path = Path(path) if path else self.data_path

        # Save manual
        (save_path / "manual.md").write_text(self.manual.content)

        # Save knowledge base
        (save_path / "knowledge_base.json").write_text(
            json.dumps(self.kb.to_dict(), indent=2)
        )

        # Save metrics
        self.metrics.save(str(save_path / "metrics.json"))

        # Save state
        state = {
            "current_generation": self.current_generation,
            "config": self.config.to_dict(),
            "results_summary": [
                {
                    "generation": r.generation,
                    "reward": r.life_log.total_reward,
                    "success": r.success,
                }
                for r in self.results
            ],
        }
        (save_path / "state.json").write_text(json.dumps(state, indent=2))

    def load_state(self, path: Optional[str] = None) -> bool:
        """Load state from disk.

        Args:
            path: Override load path

        Returns:
            True if loaded successfully
        """
        load_path = Path(path) if path else self.data_path

        try:
            # Load manual
            manual_path = load_path / "manual.md"
            if manual_path.exists():
                self.manual.update(manual_path.read_text(), 0)

            # Load knowledge base
            kb_path = load_path / "knowledge_base.json"
            if kb_path.exists():
                with open(kb_path) as f:
                    self.kb = KnowledgeBase.from_dict(json.load(f))

            # Load metrics
            metrics_path = load_path / "metrics.json"
            if metrics_path.exists():
                self.metrics = MetricsCollector.load(str(metrics_path))

            # Load state
            state_path = load_path / "state.json"
            if state_path.exists():
                with open(state_path) as f:
                    state = json.load(f)
                    self.current_generation = state.get("current_generation", 1)

            return True

        except Exception as e:
            print(f"Error loading state: {e}")
            return False

    def resume(self, environment) -> List[GenerationResult]:
        """Resume from saved state.

        Args:
            environment: The AlchemyLab environment

        Returns:
            List of GenerationResults from resumed run
        """
        if not self.load_state():
            print("No saved state found, starting fresh")
            self.current_generation = 1

        remaining = self.config.max_generations - self.current_generation + 1

        if remaining <= 0:
            print("All generations complete")
            return []

        print(f"Resuming from generation {self.current_generation}")
        return self.run(
            environment,
            num_generations=remaining,
            start_generation=self.current_generation,
        )

    def get_progress(self) -> dict:
        """Get current progress information."""
        return {
            "current_generation": self.current_generation,
            "total_generations": self.config.max_generations,
            "is_running": self.is_running,
            "generations_complete": len(self.results),
            "total_reward": sum(r.life_log.total_reward for r in self.results),
            "total_discoveries": sum(
                len([s for s in r.life_log.steps if s.reward > 0])
                for r in self.results
            ),
        }

    def get_knowledge_summary(self) -> str:
        """Get summary of accumulated knowledge."""
        lines = [
            "=" * 50,
            "ACCUMULATED KNOWLEDGE",
            "=" * 50,
            "",
            "--- MANUAL ---",
            self.manual.content[:500] + "..." if len(self.manual.content) > 500 else self.manual.content,
            "",
            "--- KNOWLEDGE BASE ---",
            self.kb.summarize(),
            "",
            "--- PATTERNS ---",
        ]

        # Get patterns from memory
        all_gens = self.memory.get_all_generations()
        if all_gens:
            detector = PatternDetector()
            patterns = detector.analyze_memories(all_gens, self.current_generation)
            lines.append(detector.summarize_patterns())
        else:
            lines.append("No patterns detected yet")

        return "\n".join(lines)


def run_prometheus(
    environment,
    config: Optional[PrometheusConfig] = None,
    num_generations: int = 10,
    data_path: str = "./prometheus_data",
    verbose: bool = True,
) -> PrometheusOrchestrator:
    """Convenience function to run the Prometheus Protocol.

    Args:
        environment: The AlchemyLab environment
        config: Optional configuration
        num_generations: Number of generations to run
        data_path: Path for data storage
        verbose: Print progress

    Returns:
        The orchestrator with results
    """
    orchestrator = PrometheusOrchestrator(
        config=config,
        data_path=data_path,
    )

    orchestrator.run(
        environment=environment,
        num_generations=num_generations,
        verbose=verbose,
    )

    return orchestrator

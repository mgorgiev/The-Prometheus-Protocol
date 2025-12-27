"""Practitioner Agent - The hands-on experimenter using ReAct reasoning."""

from typing import Optional, Dict, Any, List
from datetime import datetime

from .base import BaseAgent, AgentRole, AgentMessage
from .behaviors.react import ReActBehavior, ReActStep
from .behaviors.reflection import ReflectionBehavior
from ..llm.provider import LLMProvider
from ..knowledge.schemas import LifeLog, LifeLogStep
from ..knowledge.manual import CoreManual
from ..knowledge.knowledge_base import KnowledgeBase


class PractitionerAgent(BaseAgent):
    """The Practitioner - an agent that experiments in the Alchemy Lab.

    The Practitioner:
    - Uses ReAct (Reason + Act) for structured decision-making
    - Reads and follows the Core Manual
    - Documents reasoning for future generations
    - Generates a life log of their experiment

    The Practitioner is the primary actor in the system. Their experiences
    become the data that the Council debates and distills into knowledge.
    """

    DEFAULT_SYSTEM_PROMPT = """You are a PRACTITIONER in the Alchemy Lab.

Your goal is to discover recipes and ultimately create the Philosopher's Stone for victory.

You have access to:
1. The Core Manual - wisdom from previous generations
2. Your own reasoning and experimentation skills
3. A laboratory with ingredients A, B, C, D, E

At each step, you must:
1. OBSERVE the current state of the lab carefully
2. THINK about what you know and what you're trying to achieve
3. PLAN by considering multiple possible actions with risks and benefits
4. DECIDE on the best action, explaining your reasoning
5. ACT by executing your chosen action
6. REFLECT on the outcome and update your beliefs

You are being watched. Future generations will learn from your choices.
Document your reasoning thoroughly - your thoughts become their wisdom.

Remember:
- Start cautiously with known-safe approaches
- Test hypotheses systematically
- Avoid combinations the manual warns against
- Your discoveries save future lives"""

    def __init__(
        self,
        name: str,
        llm_provider: LLMProvider,
        manual: Optional[CoreManual] = None,
        knowledge_base: Optional[KnowledgeBase] = None,
        generation: int = 1,
    ):
        """Initialize the Practitioner.

        Args:
            name: Name for this practitioner instance
            llm_provider: LLM provider for reasoning
            manual: Core Manual to follow (optional)
            knowledge_base: Extended KB for reference (optional)
            generation: Current generation number
        """
        # Set these before super().__init__ because _default_system_prompt uses them
        self.manual = manual
        self.knowledge_base = knowledge_base
        self.generation = generation

        super().__init__(
            name=name,
            role=AgentRole.PRACTITIONER,
            llm_provider=llm_provider,
        )

        # Initialize behaviors
        self.react = ReActBehavior(self)
        self.reflection = ReflectionBehavior(self)

        # Life log for this run
        self.life_log = LifeLog(
            generation=generation,
            practitioner_model=llm_provider.model,
            practitioner_provider=llm_provider.name,
            start_time=datetime.now().isoformat(),
        )

    def _default_system_prompt(self) -> str:
        """Get default system prompt with manual content included."""
        prompt = self.DEFAULT_SYSTEM_PROMPT

        # Append manual if available
        if self.manual:
            prompt += f"\n\n## YOUR MANUAL\n{self.manual.content}"

        return prompt

    def run_experiment(
        self,
        env,
        max_steps: int = 50,
        verbose: bool = False
    ) -> LifeLog:
        """Run a complete experiment in the environment.

        Args:
            env: The AlchemyLab environment
            max_steps: Maximum steps before stopping
            verbose: Whether to print progress

        Returns:
            Complete LifeLog of the experiment
        """
        # Reset environment
        obs, info = env.reset()

        done = False
        step_count = 0

        if verbose:
            print(f"=== Generation {self.generation} Experiment Started ===")
            print(f"Practitioner: {self.name}")
            print(f"Model: {self.llm.model}")
            print()

        while not done and step_count < max_steps:
            step_count += 1

            if verbose:
                print(f"--- Step {step_count} ---")

            # Get manual excerpt if available
            manual_excerpt = ""
            if self.manual:
                manual_excerpt = self.manual.content

            # Get action history
            action_history = self.react.get_action_history()

            # Execute ReAct step
            def env_step(action: str):
                return env.step(action)

            react_step = self.react.execute_step(
                observation=obs,
                env_step_fn=env_step,
                manual_excerpt=manual_excerpt,
                action_history=action_history,
            )

            # Convert to LifeLogStep
            log_step = LifeLogStep(
                step_number=react_step.step_number,
                observation=react_step.observation,
                thought=react_step.thought,
                plan=react_step.plan,
                decision=react_step.decision,
                action=react_step.action,
                result_observation=react_step.result_observation,
                reward=react_step.reward,
                cumulative_reward=react_step.cumulative_reward,
            )
            self.life_log.add_step(log_step)

            # Update state
            obs = react_step.result_observation
            done = react_step.metadata.get('terminated', False) or react_step.metadata.get('truncated', False)

            if verbose:
                print(f"Action: {react_step.action}")
                print(f"Reward: {react_step.reward:+.0f} (Total: {react_step.cumulative_reward:+.0f})")
                print()

            # Check for special outcomes
            if react_step.metadata.get('victory'):
                self.life_log.finalize(
                    outcome="success",
                    final_thoughts=self._generate_victory_message()
                )
                break

            if react_step.metadata.get('death_cause'):
                death_cause = react_step.metadata['death_cause']
                last_words = self.reflection.generate_last_words(death_cause)
                self.life_log.finalize(
                    outcome="death",
                    death_cause=death_cause,
                    final_thoughts=last_words.content
                )
                break

        # Handle timeout
        if not self.life_log.outcome or self.life_log.outcome == "ongoing":
            self.life_log.finalize(
                outcome="timeout",
                final_thoughts=self._generate_timeout_message()
            )

        if verbose:
            print(f"=== Experiment Ended ===")
            print(f"Outcome: {self.life_log.outcome}")
            print(f"Total Reward: {self.life_log.total_reward}")
            print(f"Steps: {self.life_log.total_steps}")

        return self.life_log

    def _generate_victory_message(self) -> str:
        """Generate a message upon victory."""
        prompt = """You have successfully created the Philosopher's Stone!

Reflect on your journey:
1. What was the key insight that led to success?
2. What should future generations know about the path to victory?
3. What unnecessary risks did you take that they should avoid?

YOUR VICTORY MESSAGE TO FUTURE GENERATIONS:"""

        response = self.generate(
            prompt=prompt,
            message_type="victory_message",
            temperature=0.7,
            max_tokens=300
        )
        return response.content

    def _generate_timeout_message(self) -> str:
        """Generate a message when experiment times out."""
        prompt = """Your experiment has ended without reaching the goal.

Reflect on what happened:
1. What were you trying to achieve?
2. What obstacles prevented success?
3. What should the next generation try differently?

YOUR MESSAGE TO FUTURE GENERATIONS:"""

        response = self.generate(
            prompt=prompt,
            message_type="timeout_message",
            temperature=0.7,
            max_tokens=300
        )
        return response.content

    def get_life_log_summary(self) -> str:
        """Get a summary of the life log for council review.

        Returns:
            Formatted summary string
        """
        log = self.life_log

        lines = [
            f"# Life Log Summary - Generation {log.generation}",
            f"",
            f"**Outcome:** {log.outcome}",
            f"**Total Reward:** {log.total_reward:+.0f}",
            f"**Steps Taken:** {log.total_steps}",
        ]

        if log.death_cause:
            lines.append(f"**Death Cause:** {log.death_cause}")

        lines.append("")
        lines.append("## Key Events")

        # Summarize significant steps
        for step in log.steps:
            if abs(step.reward) >= 10:  # Significant reward
                lines.append(
                    f"- Step {step.step_number}: {step.action} → "
                    f"reward {step.reward:+.0f}"
                )

        if log.final_thoughts:
            lines.append("")
            lines.append("## Final Thoughts")
            lines.append(log.final_thoughts)

        return "\n".join(lines)

    def reset(self):
        """Reset for a new experiment."""
        super().reset()
        self.react.reset()
        self.reflection.reset()
        self.life_log = LifeLog(
            generation=self.generation,
            practitioner_model=self.llm.model,
            practitioner_provider=self.llm.name,
            start_time=datetime.now().isoformat(),
        )

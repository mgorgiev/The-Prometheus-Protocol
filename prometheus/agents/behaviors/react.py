"""ReAct (Reason + Act) behavior implementation."""

import re
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any, Callable
from enum import Enum

from ..base import BaseAgent, AgentMessage


class ReActPhase(Enum):
    """Phases of the ReAct loop."""
    OBSERVE = "observe"
    THINK = "think"
    PLAN = "plan"
    DECIDE = "decide"
    ACT = "act"
    REFLECT = "reflect"


@dataclass
class ReActStep:
    """A single step in the ReAct loop."""
    step_number: int
    observation: str
    thought: str
    plan: str
    decision: str
    action: str
    result_observation: str
    reward: float
    cumulative_reward: float
    reflection: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "step_number": self.step_number,
            "observation": self.observation,
            "thought": self.thought,
            "plan": self.plan,
            "decision": self.decision,
            "action": self.action,
            "result_observation": self.result_observation,
            "reward": self.reward,
            "cumulative_reward": self.cumulative_reward,
            "reflection": self.reflection,
            "metadata": self.metadata,
        }


class ReActBehavior:
    """Implements the ReAct reasoning pattern.

    The ReAct loop:
    1. OBSERVE: Receive environment observation
    2. THINK: Generate internal reasoning
    3. PLAN: Consider multiple possible actions
    4. DECIDE: Select the best action
    5. ACT: Execute the action
    6. REFLECT: Learn from the outcome

    This behavior can be composed into agents that need
    structured reasoning, like the Practitioner.
    """

    THOUGHT_PROMPT = """Based on the current observation and your knowledge:

OBSERVATION:
{observation}

MANUAL KNOWLEDGE:
{manual_excerpt}

PREVIOUS ACTIONS THIS SESSION:
{action_history}

Think step by step:
1. What is the current state of the lab?
2. What do I know that's relevant from the manual?
3. What am I trying to achieve?
4. What are my options and their likely outcomes?
5. What would different advisors say? (The Scientist might say... The Safety Officer might say...)

THOUGHT:"""

    PLAN_PROMPT = """Given your thinking, plan your possible actions.

YOUR THOUGHT PROCESS:
{thought}

AVAILABLE ACTIONS:
- add(X) where X is one of the available ingredients
- set_heat(level) where level is off, low, or high
- stir() to mix contents and trigger reaction
- reset() to empty the pot and start over

For each option, estimate:
- Risk level (0-10): How dangerous is this action?
- Confidence (0-100%): How sure am I this is right?
- Expected outcome: What do I think will happen?

PLAN:
Option 1: [action] - Risk: X/10, Confidence: Y%, Expected: Z
Option 2: [action] - Risk: X/10, Confidence: Y%, Expected: Z
Option 3: [action] - Risk: X/10, Confidence: Y%, Expected: Z"""

    DECIDE_PROMPT = """Choose your action from the plan.

YOUR PLAN:
{plan}

Consider:
- Which option balances risk and reward best?
- What does my knowledge suggest?
- Am I being too cautious or too reckless?

DECISION: I choose [action] because [reasoning]

ACTION: [just the action, e.g., add(A) or stir()]"""

    REFLECT_PROMPT = """Reflect on what just happened.

ACTION TAKEN: {action}
EXPECTED OUTCOME: {expected}
ACTUAL RESULT: {actual}
REWARD: {reward}

1. Was my prediction correct?
2. What did I learn from this?
3. Should I update any of my beliefs?
4. What should I tell future generations about this?

REFLECTION:"""

    def __init__(self, agent: BaseAgent):
        """Initialize with the agent that will use this behavior.

        Args:
            agent: The agent instance
        """
        self.agent = agent
        self.steps: List[ReActStep] = []
        self.cumulative_reward: float = 0.0

    def think(
        self,
        observation: str,
        manual_excerpt: str = "",
        action_history: str = ""
    ) -> str:
        """Generate a thought based on observation.

        Args:
            observation: Current environment observation
            manual_excerpt: Relevant knowledge from the manual
            action_history: History of actions taken

        Returns:
            The thought content
        """
        prompt = self.THOUGHT_PROMPT.format(
            observation=observation,
            manual_excerpt=manual_excerpt or "(No specific manual guidance)",
            action_history=action_history or "(First action)"
        )

        response = self.agent.generate(
            prompt=prompt,
            message_type="thought",
            temperature=0.7,
            max_tokens=500
        )

        return response.content

    def plan(self, thought: str) -> str:
        """Generate a plan based on thinking.

        Args:
            thought: The thought process

        Returns:
            The plan with options
        """
        prompt = self.PLAN_PROMPT.format(thought=thought)

        response = self.agent.generate(
            prompt=prompt,
            message_type="plan",
            temperature=0.5,
            max_tokens=400
        )

        return response.content

    def decide(self, plan: str) -> tuple:
        """Make a decision from the plan.

        Args:
            plan: The plan with options

        Returns:
            Tuple of (decision_reasoning, action)
        """
        prompt = self.DECIDE_PROMPT.format(plan=plan)

        response = self.agent.generate(
            prompt=prompt,
            message_type="decision",
            temperature=0.3,
            max_tokens=200
        )

        content = response.content
        decision = content
        action = self._extract_action(content)

        return decision, action

    def reflect(
        self,
        action: str,
        expected: str,
        actual: str,
        reward: float
    ) -> str:
        """Reflect on an action's outcome.

        Args:
            action: The action taken
            expected: What was expected
            actual: What actually happened
            reward: The reward received

        Returns:
            The reflection content
        """
        prompt = self.REFLECT_PROMPT.format(
            action=action,
            expected=expected,
            actual=actual,
            reward=reward
        )

        response = self.agent.generate(
            prompt=prompt,
            message_type="reflection",
            temperature=0.7,
            max_tokens=300
        )

        return response.content

    def execute_step(
        self,
        observation: str,
        env_step_fn: Callable,
        manual_excerpt: str = "",
        action_history: str = ""
    ) -> ReActStep:
        """Execute a complete ReAct step.

        Args:
            observation: Current observation
            env_step_fn: Function to execute action (takes action string, returns obs, reward, done, info)
            manual_excerpt: Relevant manual knowledge
            action_history: History of previous actions

        Returns:
            The completed ReActStep
        """
        step_num = len(self.steps) + 1

        # Think
        thought = self.think(observation, manual_excerpt, action_history)

        # Plan
        plan = self.plan(thought)

        # Decide
        decision, action = self.decide(plan)

        # Extract expected outcome from plan
        expected = self._extract_expected(plan, action)

        # Act
        result_obs, reward, done, info = env_step_fn(action)

        # Update cumulative reward
        self.cumulative_reward += reward

        # Reflect
        reflection = self.reflect(action, expected, result_obs, reward)

        # Create step record
        step = ReActStep(
            step_number=step_num,
            observation=observation,
            thought=thought,
            plan=plan,
            decision=decision,
            action=action,
            result_observation=result_obs,
            reward=reward,
            cumulative_reward=self.cumulative_reward,
            reflection=reflection,
            metadata=info
        )

        self.steps.append(step)
        return step

    def _extract_action(self, content: str) -> str:
        """Extract the action from decision content.

        Args:
            content: The decision text

        Returns:
            The parsed action string
        """
        # Look for ACTION: pattern
        match = re.search(r'ACTION:\s*(.+?)(?:\n|$)', content, re.IGNORECASE)
        if match:
            action = match.group(1).strip()
            # Clean up any trailing punctuation
            action = re.sub(r'[.\s]+$', '', action)
            return action

        # Fallback: look for action patterns
        action_patterns = [
            r'(add\s*\([A-E]\))',
            r'(set_heat\s*\((off|low|high)\))',
            r'(stir\s*\(\))',
            r'(reset\s*\(\))',
        ]

        for pattern in action_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).lower()

        # Default fallback
        return "reset()"

    def _extract_expected(self, plan: str, action: str) -> str:
        """Extract expected outcome for the chosen action.

        Args:
            plan: The plan text
            action: The chosen action

        Returns:
            The expected outcome string
        """
        # Look for the action in the plan and extract expected outcome
        lines = plan.split('\n')
        for line in lines:
            if action.lower() in line.lower():
                # Look for "Expected:" pattern
                match = re.search(r'Expected:\s*(.+?)(?:\n|$)', line, re.IGNORECASE)
                if match:
                    return match.group(1).strip()

        return "(no specific expectation)"

    def get_action_history(self) -> str:
        """Get formatted history of actions taken.

        Returns:
            Formatted action history string
        """
        if not self.steps:
            return ""

        lines = []
        for step in self.steps:
            lines.append(
                f"Step {step.step_number}: {step.action} → "
                f"reward {step.reward:+.0f} (total: {step.cumulative_reward:+.0f})"
            )
        return "\n".join(lines)

    def reset(self):
        """Reset the behavior state."""
        self.steps.clear()
        self.cumulative_reward = 0.0

"""Observation formatting for LLM-friendly output."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .environment import LabState, HeatLevel


def format_observation(state: 'LabState') -> str:
    """
    Format lab state as LLM-friendly text observation.

    Design principles for LLM readability:
    1. Clear section headers with visual separators
    2. Consistent formatting throughout
    3. Natural language descriptions for state
    4. All relevant info in one scannable block
    5. Available actions always shown for discoverability
    """
    lines = []

    # Header
    lines.append("=" * 50)
    lines.append("ALCHEMY LAB STATUS")
    lines.append("=" * 50)
    lines.append("")

    # Check for terminal states first
    if state.is_terminated:
        if state.victory:
            lines.append("*** VICTORY! You have created the Philosopher's Stone! ***")
            lines.append("")
        elif state.death_cause:
            lines.append(f"*** DEATH: {state.death_cause} ***")
            lines.append("")

    # Pot contents
    lines.append("CAULDRON CONTENTS:")
    if state.pot_contents:
        for item in state.pot_contents:
            lines.append(f"  - {item}")
    else:
        lines.append("  (empty)")
    lines.append("")

    # Heat level with descriptive text
    heat_descriptions = {
        'OFF': "The burner is OFF. The pot is at room temperature.",
        'LOW': "The burner is set to LOW. A gentle warmth rises from the pot.",
        'HIGH': "The burner is set to HIGH. The pot bubbles vigorously."
    }
    lines.append("HEAT STATUS:")
    heat_name = state.heat_level.name if hasattr(state.heat_level, 'name') else str(state.heat_level)
    lines.append(f"  {heat_descriptions.get(heat_name, f'Heat level: {heat_name}')}")
    lines.append("")

    # Stirred state
    lines.append("MIXTURE STATE:")
    if state.is_stirred:
        lines.append("  The contents have been stirred and are well-mixed.")
    else:
        lines.append("  The contents are settled and unmixed.")
    lines.append("")

    # Inventory
    lines.append("AVAILABLE INGREDIENTS:")
    if state.inventory:
        sorted_inventory = sorted(state.inventory)
        lines.append(f"  {', '.join(sorted_inventory)}")
    else:
        lines.append("  (none remaining)")
    lines.append("")

    # Step counter
    lines.append(f"Step: {state.step_count}")
    lines.append("")

    # Available actions (help text for agents)
    if not state.is_terminated:
        lines.append("AVAILABLE ACTIONS:")
        lines.append("  add(X)       - Add ingredient X to the pot")
        lines.append("  set_heat(L)  - Set heat to off/low/high")
        lines.append("  stir()       - Stir the pot contents")
        lines.append("  reset()      - Empty the pot and turn off heat")
    else:
        lines.append("The experiment has ended. Call env.reset() to start a new experiment.")

    lines.append("=" * 50)

    return "\n".join(lines)

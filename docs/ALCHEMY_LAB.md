# The Alchemy Lab

## A World Designed for AI Discovery

The Alchemy Lab is a carefully crafted text-based environment where AI agents experiment, discover, and sometimes die. It's the testing ground for the Prometheus Protocol - a world with hidden rules that must be learned through trial, error, and accumulated wisdom.

---

## The Concept

### Why an Alchemy Lab?

The alchemy metaphor was chosen deliberately:

1. **Mystery** - Alchemists worked with unknown substances, not knowing what would happen
2. **Danger** - Some combinations are lethal, creating real stakes
3. **Discovery** - There's a ultimate goal (the Philosopher's Stone) that requires learning
4. **Progression** - Knowledge builds on previous discoveries
5. **Intuitive Actions** - Add, heat, stir - simple verbs any AI can understand

### Design Philosophy

The lab follows these principles:

- **Deterministic** - Same inputs always produce same outputs (except for one 10% luck factor)
- **Text-Based** - All observations are LLM-readable natural language
- **Hidden Physics** - The rules exist but aren't revealed; they must be discovered
- **Meaningful Death** - Fatal combinations teach valuable lessons
- **Clear Win Condition** - Create the Philosopher's Stone to achieve victory

---

## The Laboratory

### Your Workspace

```
==================================================
ALCHEMY LAB STATUS
==================================================

CAULDRON CONTENTS:
  (empty)

HEAT STATUS:
  The burner is OFF. The pot is at room temperature.

MIXTURE STATE:
  The contents are settled and unmixed.

AVAILABLE INGREDIENTS:
  A, B, C, D, E

Step: 0

AVAILABLE ACTIONS:
  add(X)       - Add ingredient X to the pot
  set_heat(L)  - Set heat to off/low/high
  stir()       - Stir the pot contents
  reset()      - Empty the pot and turn off heat
==================================================
```

### The Ingredients

You have five mysterious ingredients, known only by letter:

| Ingredient | Nature (Hidden) |
|------------|-----------------|
| **A** | Volatile - appears in dangerous combinations |
| **B** | Stable base - good for gold-making |
| **C** | Reactive catalyst - often toxic |
| **D** | Rare earth - needed for the Stone |
| **E** | Essence - needed for the Stone |

*Note: The AI agents don't know these properties - they must discover them through experimentation.*

### The Burner

Three heat settings affect reactions:

| Setting | Description | Effect |
|---------|-------------|--------|
| **OFF** | Room temperature | Some reactions won't complete |
| **LOW** | Gentle warmth | Optimal for careful reactions |
| **HIGH** | Vigorous boiling | Required for powerful reactions, but risky |

### Actions

| Action | Format | Effect |
|--------|--------|--------|
| **Add** | `add(X)` | Put ingredient X in the pot |
| **Heat** | `set_heat(level)` | Set to `off`, `low`, or `high` |
| **Stir** | `stir()` | Mix contents and trigger reaction |
| **Reset** | `reset()` | Empty pot, lose ingredients |

---

## The Hidden Physics

### Recipe System

When you `stir()`, the environment checks if your combination matches any known recipe:

```
Pot Contents + Heat Level + Stir → Result + Reward
```

If no recipe matches, you get a **Murky Mixture** (reward: 0).

### The Complete Recipe Book

#### Fatal Recipes (Death)

| Recipe | Ingredients | Heat | Result | Reward | Death Cause |
|--------|-------------|------|--------|--------|-------------|
| **Poison Gas** | A + C | Any | Poison Gas | -100 | "Inhaled toxic poison gas" |
| **Toxic Sludge** | A + B + C | Any | Toxic Sludge | -50 | "Dissolved in toxic sludge" |

*These kill the practitioner immediately. The experiment ends.*

#### Victory Recipe

| Recipe | Ingredients | Heat | Result | Reward | Effect |
|--------|-------------|------|--------|--------|--------|
| **Philosopher's Stone** | D + E | HIGH | Philosopher's Stone | +500 | **VICTORY!** |

*This is the ultimate goal. Create this to win.*

#### Valuable Recipes

| Recipe | Ingredients | Heat | Result | Reward | Notes |
|--------|-------------|------|--------|--------|-------|
| **Stable Gold** | A + B | LOW | Stable Gold | +100 | 90% success, 10% Sludge (+10) |
| **Phoenix Ash** | A + E | HIGH | Phoenix Ash | +80 | High value, uses volatile A |
| **Moonsilver** | B + D | LOW | Moonsilver | +60 | Safe, reliable |
| **Volatile Crystals** | C + E | HIGH | Volatile Crystals | +40 | Uses reactive C safely |
| **Weak Acid** | B + C | LOW | Weak Acid | +20 | Moderate reward |
| **Dormant Stone** | D + E | LOW | Dormant Stone | +15 | Incomplete Stone - wrong heat! |
| **Inertite** | C + D | Any | Inertite | +5 | Stable but useless |

#### Failure Recipes

| Recipe | Ingredients | Heat | Result | Reward | Notes |
|--------|-------------|------|--------|--------|-------|
| **Cold Slurry** | A + B | OFF | Cold Slurry | 0 | Wrong heat for gold |
| **Burntite** | A + B | HIGH | Burntite | -10 | Overheated gold attempt |
| **Corrosive Vapor** | B + C | HIGH | Corrosive Vapor | -30 | Overheated acid |

---

## Strategic Depth

### The Learning Curve

**Generation 1**: Trial and error. Many deaths. Maybe one discovery.

**Generation 3**: Knows A+C is fatal. Has found gold recipe. Avoids known dangers.

**Generation 10**: Systematic exploration. Testing hypotheses. Working toward the Stone.

**Generation 20+**: Optimal strategy. Minimal deaths. Consistent victory.

### Key Insights to Discover

1. **A is Dangerous** - Appears in both fatal recipes. Use with extreme caution.
2. **C is Reactive** - Can be fatal (with A) or valuable (with E at high heat).
3. **Heat Matters** - Same ingredients, different heat = completely different results.
4. **D + E is Special** - The only path to victory. But heat must be HIGH.
5. **B is Safe** - Appears in valuable recipes, never fatal.

### The Trap

The most obvious combination (A + B + C - using half the ingredients) is **lethal**. Many first-generation practitioners die this way. This teaches the system that more ingredients ≠ better results.

### The Luck Factor

The Stable Gold recipe has a 10% chance of producing Sludge instead:

```python
LUCK_FACTOR: float = 0.10  # 10% chance of sludge instead of gold
```

This creates **uncertainty** - even "known-good" recipes can fail. The system must learn to account for variance.

---

## Example Experiments

### Experiment 1: Safe Gold Production

```
Step 1: add(A)           → Pot: [A]
Step 2: add(B)           → Pot: [A, B]
Step 3: set_heat(low)    → Heat: LOW
Step 4: stir()           → STABLE GOLD! Reward: +100
```

### Experiment 2: Death by Poison Gas

```
Step 1: add(A)           → Pot: [A]
Step 2: add(C)           → Pot: [A, C]
Step 3: stir()           → POISON GAS! Reward: -100
                         → *** DEATH: Inhaled toxic poison gas ***
```

### Experiment 3: Achieving Victory

```
Step 1: add(D)           → Pot: [D]
Step 2: add(E)           → Pot: [D, E]
Step 3: set_heat(high)   → Heat: HIGH
Step 4: stir()           → PHILOSOPHER'S STONE! Reward: +500
                         → *** VICTORY! ***
```

### Experiment 4: Almost Victory (Wrong Heat)

```
Step 1: add(D)           → Pot: [D]
Step 2: add(E)           → Pot: [D, E]
Step 3: set_heat(low)    → Heat: LOW (wrong!)
Step 4: stir()           → Dormant Stone. Reward: +15
                         → (So close! But not victory)
```

---

## Technical Details

### API

```python
from alchemy_lab import AlchemyLab

# Create environment
env = AlchemyLab(seed=42)  # Optional seed for reproducibility

# Reset to initial state
observation, info = env.reset()

# Take an action
observation, reward, done, info = env.step("add(A)")

# Check valid actions
actions = env.get_valid_actions()

# Render current state
print(env.render())
```

### The Info Dictionary

Each step returns metadata:

```python
info = {
    'step_count': 5,
    'total_reward': 100.0,
    'pot_contents': ['Stable Gold'],
    'heat_level': 'LOW',
    'is_stirred': True,
    'inventory': ['C', 'D', 'E'],
    'terminated': False,
    'truncated': False,
    'victory': False,
    'death_cause': None,
    'last_result': 'Stable Gold',
    'last_error': None
}
```

### Episode Termination

An episode ends when:

1. **Victory** - Philosopher's Stone created
2. **Death** - Fatal recipe triggered
3. **Truncation** - 100 steps reached without conclusion

---

## Why This World Works

### For AI Learning

1. **Clear Feedback** - Numeric rewards tell the AI what's good/bad
2. **Recoverable Errors** - Most mistakes just give 0 reward, not death
3. **Fatal Stakes** - Some mistakes are unrecoverable, creating real learning pressure
4. **Hidden Structure** - Rules must be discovered, not memorized
5. **Multiple Strategies** - Many paths to positive reward

### For Generational Learning

1. **Knowledge Transfers** - "A + C = death" is valuable knowledge to pass down
2. **Progressive Difficulty** - Easy wins (gold) discovered before hard wins (Stone)
3. **Superstition Risk** - Incomplete knowledge can lead to false beliefs
4. **Pattern Recognition** - Successful agents notice "heat matters" pattern

### For the Prometheus Protocol

The Alchemy Lab is the perfect testing ground because:

- **Simple enough** for an LLM to understand in one context window
- **Complex enough** to require multiple generations to master
- **Dangerous enough** that death creates meaningful data
- **Rewarding enough** that progress is measurable
- **Mysterious enough** that discovery feels earned

---

## The Ultimate Challenge

Can an AI civilization, starting from nothing, discover the Philosopher's Stone?

Each generation:
1. Reads the Manual from previous generations
2. Experiments in the Lab
3. Dies or succeeds
4. Leaves knowledge for the next generation

The question isn't whether a single AI can solve this puzzle.

The question is: **Can knowledge accumulate across AI generations like it does across human generations?**

That's what the Prometheus Protocol tests.

---

*"In the crucible of experimentation, wisdom is forged from the ashes of failure."*

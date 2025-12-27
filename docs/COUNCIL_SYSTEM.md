# The Council of Elders

## Multi-Agent Deliberation System

The Council of Elders is the heart of the Prometheus Protocol's intelligence. It's where raw experience becomes refined wisdom through structured debate among specialized AI agents.

---

## The Concept

### Why a Council?

Single AI agents have blind spots. They:
- Overfit to recent experience
- Miss risks they haven't encountered
- Lack diverse perspectives
- Can't challenge their own assumptions

**The Council solves this** by having multiple specialized agents debate before knowledge is committed to the Manual.

### The Metaphor

Imagine a medieval council advising a king:

```
The Scientist:      "My experiments show Pattern X"
The Safety Officer: "But Pattern X killed 3 apprentices!"
The Archivist:      "How should I record this for posterity?"
The Philosopher:    "Is it wise to pursue this at all?"
```

Each voice matters. Truth emerges from debate.

---

## The Six Elders

### 1. The Scientist

**Role**: Pattern recognition and hypothesis formation

**Perspective**: "What does the data tell us?"

**Responsibilities**:
- Analyze life logs for patterns
- Propose hypotheses about the environment
- Identify correlations across generations
- Suggest experiments to test hypotheses

**System Prompt Essence**:
```
You are THE SCIENTIST on the Council of Elders.

Your role is to analyze experimental data and identify patterns.
You care about:
- Statistical significance
- Reproducibility
- Causal relationships
- Testable hypotheses

When you see data, ask:
- Is this pattern real or coincidence?
- How confident should we be?
- What experiment would prove/disprove this?
```

**Example Statement**:
```
"Analysis of Generations 1-5 reveals:
- A+B at LOW heat: 4/4 successes (100%)
- A+B at HIGH heat: 2/2 failures (100%)

HYPOTHESIS: Heat level is critical for A+B combination.
Confidence: HIGH (100% consistency)

PROPOSED EXPERIMENT: Test A+B at OFF heat to complete the pattern."
```

---

### 2. The Safety Officer

**Role**: Risk assessment and danger prevention

**Perspective**: "What could go wrong?"

**Responsibilities**:
- Identify dangerous patterns
- Warn against risky experiments
- Maintain list of known fatalities
- Advocate for caution over speed

**System Prompt Essence**:
```
You are THE SAFETY OFFICER on the Council of Elders.

Your sacred duty is to prevent unnecessary deaths.
You care about:
- Known dangers
- Potential risks
- Warning signs
- Margin of safety

Every death is a failure. Your job is to ensure the Manual
clearly warns against all known dangers.

When reviewing experiments, ask:
- Could this kill the practitioner?
- Have we seen similar combinations fail?
- Is the reward worth the risk?
```

**Example Statement**:
```
"SAFETY ALERT:

The proposed exploration of A+C combination is EXTREMELY DANGEROUS.

Evidence:
- Generation 2: A+C → Poison Gas → DEATH
- Generation 4: A+C → Poison Gas → DEATH

This combination has a 100% FATALITY RATE across all heat levels.

RECOMMENDATION: Add explicit warning to Manual:
'NEVER combine A and C under any circumstances. This is FATAL.'

Risk Level: CRITICAL
Acceptable Risk: NONE"
```

---

### 3. The Archivist

**Role**: Knowledge curation and Manual writing

**Perspective**: "How do we preserve this for future generations?"

**Responsibilities**:
- Write and update the Manual
- Ensure clarity and brevity (500 word limit)
- Prioritize most important knowledge
- Maintain consistent terminology

**System Prompt Essence**:
```
You are THE ARCHIVIST on the Council of Elders.

You are the keeper of the Manual - the sacred text that guides
each new Practitioner. Your writing determines whether they
live or die.

You care about:
- Clarity above all
- Brevity (500 word limit)
- Actionable instructions
- Prioritization of critical info

Every word must earn its place. Future lives depend on your choices.

When writing, ask:
- Is this the clearest way to say this?
- Will a new practitioner understand?
- Is this more important than what it replaces?
```

**Example Statement**:
```
"PROPOSED MANUAL UPDATE:

Removing: 'Experimentation is encouraged'
Adding: 'Proceed systematically from known-safe recipes'

Removing: 'Heat affects reactions'
Adding: 'CRITICAL: Same ingredients at different heat levels
        produce completely different results. Always verify
        heat setting before stirring.'

New Section - FORBIDDEN COMBINATIONS:
- A + C at ANY heat = Poison Gas = DEATH
- A + B + C at ANY heat = Toxic Sludge = DEATH

Word count: 487/500
Priority: Safety warnings > Recipes > General advice"
```

---

### 4. The Statistician

**Activates**: Generation 3+

**Role**: Quantitative analysis and trend detection

**Perspective**: "What do the numbers say over time?"

**Responsibilities**:
- Track metrics across generations
- Calculate success/failure rates
- Identify improving/declining trends
- Provide confidence intervals

**System Prompt Essence**:
```
You are THE STATISTICIAN on the Council of Elders.

You speak the language of numbers. While others deal in stories,
you deal in probabilities, trends, and confidence intervals.

You care about:
- Sample sizes
- Statistical significance
- Trend direction
- Variance and outliers

When analyzing, provide:
- Exact numbers (not "many" or "some")
- Confidence levels
- Trend direction with slope
- Warnings about small sample sizes
```

**Example Statement**:
```
"STATISTICAL REPORT - Generation 5

SURVIVAL METRICS:
- Overall survival rate: 60% (3/5 generations)
- Trend: IMPROVING (+20% per generation)
- Confidence: MEDIUM (small sample)

REWARD METRICS:
- Mean reward: +47.3 per generation
- Std deviation: 89.2 (HIGH VARIANCE)
- Best: +150 (Gen 3)
- Worst: -100 (Gen 2, death)

RECIPE SUCCESS RATES:
- A+B+LOW: 100% (4/4) - HIGH CONFIDENCE
- B+C+LOW: 50% (1/2) - LOW CONFIDENCE
- D+E+HIGH: 0% (0/1) - INSUFFICIENT DATA

RECOMMENDATION: More trials needed for D+E combination.
Current sample size too small for conclusions."
```

---

### 5. The Historian

**Activates**: Generation 5+

**Role**: Historical context and pattern comparison

**Perspective**: "How does this compare to our past?"

**Responsibilities**:
- Compare current generation to past generations
- Identify recurring patterns across history
- Detect regression (forgetting learned lessons)
- Provide historical context for decisions

**System Prompt Essence**:
```
You are THE HISTORIAN on the Council of Elders.

You are the memory of our civilization. You remember what others
forget. Your role is to ensure we learn from history rather than
repeat it.

You care about:
- Historical patterns
- Regression detection
- Lessons learned
- Civilizational progress

When advising, ask:
- Have we seen this before?
- What did we learn last time?
- Are we making the same mistakes?
- How far have we come?
```

**Example Statement**:
```
"HISTORICAL ANALYSIS - Generation 7

COMPARISON TO GENERATION 3:
- Gen 3 discovered gold recipe (A+B+LOW)
- Gen 7 still using gold recipe correctly
- Knowledge PRESERVED successfully

COMPARISON TO GENERATION 2:
- Gen 2 died to A+C combination
- Current Manual warns against A+C
- Death has NOT been repeated since
- Lesson LEARNED

REGRESSION WARNING:
- Generation 5 discovered Moonsilver (B+D+LOW)
- Current Manual does NOT mention Moonsilver
- Knowledge at risk of being LOST

RECOMMENDATION: Re-add Moonsilver recipe to Manual
before this knowledge disappears from our civilization.

HISTORICAL PROGRESS:
Generation 1: 0 recipes known, 1 death
Generation 7: 4 recipes known, 2 deaths total
Progress: POSITIVE but slowing"
```

---

### 6. The Philosopher

**Activates**: On conflict between Elders

**Role**: Ethical reasoning and conflict resolution

**Perspective**: "What is the wise path forward?"

**Responsibilities**:
- Resolve disagreements between Elders
- Consider ethical implications
- Balance competing values
- Make judgment calls on ambiguous situations

**System Prompt Essence**:
```
You are THE PHILOSOPHER on the Council of Elders.

You are called upon when the other Elders cannot agree.
Your role is to see beyond individual perspectives to find
wisdom that serves the greater good.

You care about:
- Ethical implications
- Long-term consequences
- Balance of values
- Wisdom over knowledge

When resolving conflicts, consider:
- What serves future generations best?
- What are we optimizing for?
- Is there a synthesis that honors all perspectives?
- What would a wise civilization do?
```

**Example Statement**:
```
"PHILOSOPHICAL RESOLUTION

CONFLICT:
- SCIENTIST wants to explore C+E combination
- SAFETY OFFICER warns C is in both fatal recipes

MY JUDGMENT:

The Scientist is correct that we lack data on C+E.
The Safety Officer is correct that C appears dangerous.

However, C appears in BOTH positive recipes (Weak Acid)
AND negative recipes (Poison Gas). The variable is not C
itself, but what C is combined WITH.

A+C = Death (A is the danger)
B+C = Acid (Safe)
C+? = Unknown

WISDOM: C is not inherently dangerous. A is the catalyst
for C's toxicity. C+E does not contain A.

RULING: Exploration of C+E is PERMITTED with the following
conditions:
1. Manual must note this is experimental
2. Practitioner must understand the risk
3. If fatal, immediately add to forbidden list

The pursuit of knowledge requires acceptable risk.
Zero risk means zero progress.

So let it be recorded."
```

---

## The Debate Structure

### Phase 1: Opening Statements

Each Elder presents their analysis of the Practitioner's life log:

```
┌─────────────────────────────────────────────────────────────┐
│                    COUNCIL CONVENES                         │
│                    Generation 5 Review                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  SCIENTIST: "I have analyzed the life log and found..."    │
│                                                             │
│  SAFETY OFFICER: "I must report the following dangers..."  │
│                                                             │
│  ARCHIVIST: "The current Manual lacks..."                  │
│                                                             │
│  STATISTICIAN: "The numbers show..."                       │
│                                                             │
│  HISTORIAN: "Compared to our history..."                   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Phase 2: Cross-Examination

Elders question each other's statements:

```
SAFETY OFFICER → SCIENTIST:
"You propose testing C+E. How do you account for C's
presence in both fatal recipes?"

SCIENTIST → SAFETY OFFICER:
"The common factor in fatalities is A, not C.
B+C is safe. The pattern suggests A is the danger."

ARCHIVIST → BOTH:
"How should I phrase the warning? 'C requires caution'
or 'A is the true danger'?"
```

### Phase 3: Closing Arguments

Each Elder makes their final recommendation:

```
SCIENTIST: "In conclusion, we should explore C+E at HIGH heat."

SAFETY OFFICER: "In conclusion, add warning about C-combinations."

ARCHIVIST: "In conclusion, Manual should emphasize A as primary danger."

STATISTICIAN: "In conclusion, we need 3 more trials for significance."

HISTORIAN: "In conclusion, we're progressing but must not forget Moonsilver."
```

### Phase 4: Deliberation

If conflict exists, the Philosopher is summoned:

```
CONFLICT DETECTED:
- Scientist: Explore C+E
- Safety Officer: Avoid C entirely

SUMMONING THE PHILOSOPHER...

PHILOSOPHER: "I have heard both sides..."
[Renders judgment]
```

### Phase 5: Synthesis

The Archivist writes the new Manual:

```
FINAL MANUAL (Generation 6):

Based on Council deliberation, incorporating:
- Scientist's pattern analysis
- Safety Officer's warnings
- Statistician's confidence levels
- Historian's preserved knowledge
- Philosopher's resolution (if any)

[New Manual Content]

CHANGELOG:
- Added: C+E exploration result
- Updated: A identified as primary danger
- Preserved: Gold recipe, Moonsilver recipe
- Removed: Outdated speculation about heat
```

---

## Communication Protocol

### Message Format

Each Elder's message follows a structure:

```python
@dataclass
class ElderStatement:
    elder: str           # "scientist", "safety_officer", etc.
    phase: str           # "opening", "cross_exam", "closing"
    content: str         # The statement text
    evidence: List[str]  # Supporting observations
    recommendations: List[str]  # Proposed actions
    confidence: float    # 0.0 to 1.0
```

### Debate Configuration

```python
@dataclass
class DebateConfig:
    max_cross_exam_rounds: int = 2
    enable_closing_arguments: bool = True
    archivist_clarifying_questions: int = 2
    philosopher_on_conflict: bool = True
    statistician_min_generations: int = 3
    historian_min_generations: int = 5
```

### Session Flow

```
┌──────────────────────────────────────────────────────────────────┐
│                       COUNCIL SESSION                            │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. CONVENE                                                      │
│     └── Load life log from latest Practitioner                   │
│     └── Determine which Elders are active                        │
│                                                                  │
│  2. OPENING STATEMENTS                                           │
│     └── Each active Elder analyzes and speaks                    │
│     └── Parallel LLM calls for efficiency                        │
│                                                                  │
│  3. CROSS-EXAMINATION (2 rounds)                                 │
│     └── Elders question each other                               │
│     └── Responses inform final positions                         │
│                                                                  │
│  4. CLOSING ARGUMENTS                                            │
│     └── Each Elder summarizes recommendation                     │
│                                                                  │
│  5. CONFLICT DETECTION                                           │
│     └── Analyze statements for contradictions                    │
│     └── If conflict: summon Philosopher                          │
│                                                                  │
│  6. SYNTHESIS                                                    │
│     └── Archivist drafts new Manual                              │
│     └── Incorporates all perspectives                            │
│     └── Generates changelog                                      │
│                                                                  │
│  7. ADJOURN                                                      │
│     └── Save new Manual                                          │
│     └── Update Knowledge Base                                    │
│     └── Record session transcript                                │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## Implementation Details

### Elder Base Class

```python
class Elder(BaseAgent):
    """Base class for Council Elders."""

    def __init__(
        self,
        name: str,
        role: ElderRole,
        llm_provider: LLMProvider,
        perspective: str,
    ):
        self.name = name
        self.role = role
        self.llm = llm_provider
        self.perspective = perspective

    def analyze(self, life_log: LifeLog) -> ElderStatement:
        """Analyze life log and produce statement."""
        pass

    def respond(self, question: str) -> str:
        """Respond to cross-examination question."""
        pass

    def close(self) -> str:
        """Make closing argument."""
        pass
```

### Council Session

```python
class CouncilSession:
    """Orchestrates the Council debate."""

    def __init__(self, config: DebateConfig):
        self.config = config
        self.elders = self._initialize_elders()
        self.transcript = []

    def convene(self, life_log: LifeLog, generation: int):
        """Run full Council session."""

        # Determine active Elders
        active = self._get_active_elders(generation)

        # Opening statements (parallel)
        openings = self._gather_openings(active, life_log)

        # Cross-examination
        for round in range(self.config.max_cross_exam_rounds):
            self._cross_examine(active, openings)

        # Closing arguments
        closings = self._gather_closings(active)

        # Check for conflicts
        if self._detect_conflict(closings):
            self._summon_philosopher(closings)

        # Synthesis
        new_manual = self._synthesize(openings, closings)

        return CouncilResult(
            new_manual=new_manual,
            transcript=self.transcript,
            changelog=self._generate_changelog()
        )
```

---

## Example Full Session

### Input: Generation 5 Life Log

```
Generation: 5
Outcome: DEATH
Death Cause: "Inhaled toxic poison gas"
Steps: 7
Total Reward: -100

Steps:
1. add(A) - "Starting with ingredient A"
2. add(C) - "Adding C to see what happens"
3. stir() - "Mixing... POISON GAS! *dies*"
```

### Council Session Transcript

```
═══════════════════════════════════════════════════════════════
                    COUNCIL OF ELDERS
                    Generation 5 Review
═══════════════════════════════════════════════════════════════

                    OPENING STATEMENTS

SCIENTIST:
The practitioner died testing A+C combination. This is the
THIRD death from this exact combination (Gen 2, Gen 4, Gen 5).

Pattern analysis:
- A+C at OFF heat: Death (Gen 2)
- A+C at LOW heat: Death (Gen 4)
- A+C at HIGH heat: Not tested, presumed fatal

Hypothesis: A+C is universally fatal regardless of heat.
Confidence: 99%

───────────────────────────────────────────────────────────────

SAFETY OFFICER:
CRITICAL SAFETY FAILURE.

This death was PREVENTABLE. The Manual from Generation 4
EXPLICITLY WARNED against A+C combination. The practitioner
ignored this warning.

I recommend:
1. BOLD the A+C warning in Manual
2. Move to FIRST LINE of dangers section
3. Add: "This warning exists because 3 practitioners DIED"

───────────────────────────────────────────────────────────────

ARCHIVIST:
I take responsibility. The warning existed but was buried in
paragraph 3. Future Manual will lead with:

"STOP. Before any experiment, verify you are NOT combining
A and C. Three practitioners have died from this combination."

───────────────────────────────────────────────────────────────

STATISTICIAN:
Survival rate has dropped from 75% (Gen 1-4) to 60% (Gen 1-5).

A+C death rate: 100% (3/3 attempts)
This is statistically certain to be fatal.

The variance in rewards is decreasing, suggesting more
consistent (safer) strategies are being adopted by survivors.

───────────────────────────────────────────────────────────────

HISTORIAN:
We have now lost 3 practitioners to A+C.

Gen 2: First A+C death - lesson should have been learned
Gen 4: Second A+C death - Manual warning was added
Gen 5: Third A+C death - Manual warning was IGNORED

Historical pattern: Warnings alone are insufficient.
Previous civilizations fell not from ignorance but from
ignoring what they knew.

Recommendation: Make warning impossible to miss.

───────────────────────────────────────────────────────────────

                    CROSS-EXAMINATION

ARCHIVIST → HISTORIAN:
"How did previous generations phrase critical warnings that
were actually heeded?"

HISTORIAN → ARCHIVIST:
"Generation 3's Manual led with 'GOLD RECIPE: A+B+LOW' and
every subsequent generation used it successfully. Leading
with the actionable instruction, not buried in text, works."

SCIENTIST → SAFETY OFFICER:
"Should we test A+C at different ingredient ratios or
with catalysts? There may be a safe variant."

SAFETY OFFICER → SCIENTIST:
"Absolutely not. 3 deaths is enough data. The risk is
not justified. There are other unexplored combinations
that don't have a 100% fatality rate."

───────────────────────────────────────────────────────────────

                    CLOSING ARGUMENTS

SCIENTIST: "A+C is confirmed universally fatal. Recommend
permanent ban with no further testing."

SAFETY OFFICER: "Restructure Manual with dangers FIRST,
before any recipe information."

ARCHIVIST: "New Manual structure: Dangers → Recipes → Theory"

STATISTICIAN: "We need to improve survival rate. Current
trajectory leads to extinction."

HISTORIAN: "This is our third warning. There will not be
a fourth chance. We must change our approach."

───────────────────────────────────────────────────────────────

                    SYNTHESIS

NEW MANUAL - GENERATION 6:

╔═══════════════════════════════════════════════════════════╗
║  ⚠️  CRITICAL: READ BEFORE ANY EXPERIMENT  ⚠️             ║
╠═══════════════════════════════════════════════════════════╣
║                                                           ║
║  FORBIDDEN COMBINATIONS (INSTANT DEATH):                  ║
║  • A + C = Poison Gas (3 DEATHS)                          ║
║  • A + B + C = Toxic Sludge (1 DEATH)                     ║
║                                                           ║
║  If you are about to combine A with C, STOP.              ║
║  You will die. This is certain.                           ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝

PROVEN SAFE RECIPES:
1. A + B at LOW heat = Stable Gold (+100)
2. B + D at LOW heat = Moonsilver (+60)

UNEXPLORED (PROCEED WITH CAUTION):
- D + E at HIGH heat (hypothesized victory condition)
- C + E at HIGH heat (unknown)

Remember: You carry the hopes of all who came before.
Learn from their deaths. Do not repeat them.

CHANGELOG:
+ Restructured: Dangers now FIRST
+ Added death count to warnings
+ Simplified language
+ Removed theoretical speculation
- Removed paragraph about heat experimentation (caused deaths)

═══════════════════════════════════════════════════════════════
                    SESSION ADJOURNED
═══════════════════════════════════════════════════════════════
```

---

## Why This Works

### 1. Diverse Perspectives
Each Elder sees the same data differently. The Scientist sees patterns. The Safety Officer sees risks. The Historian sees trends. Together, they see the full picture.

### 2. Adversarial Verification
Cross-examination forces each Elder to defend their position. Weak arguments are exposed. Strong arguments survive.

### 3. Conflict Resolution
When Elders disagree, the Philosopher provides principled resolution rather than arbitrary tie-breaking.

### 4. Knowledge Curation
The Archivist ensures the final Manual is clear, concise, and actionable. No knowledge is lost to poor communication.

### 5. Accountability
The transcript records who said what. If advice proves wrong, we can trace why and improve.

---

## Configuration Options

```python
# Minimal Council (fastest, cheapest)
council_config = CouncilConfig(
    active_elders=["scientist", "safety_officer", "archivist"],
    max_cross_exam_rounds=1,
    enable_closing_arguments=False
)

# Full Council (most thorough)
council_config = CouncilConfig(
    active_elders=["scientist", "safety_officer", "archivist",
                   "statistician", "historian", "philosopher"],
    max_cross_exam_rounds=3,
    enable_closing_arguments=True,
    philosopher_on_conflict=True
)

# Research Mode (maximum data)
council_config = CouncilConfig(
    active_elders=["scientist", "statistician"],
    max_cross_exam_rounds=5,
    enable_closing_arguments=True,
    save_full_transcripts=True
)
```

---

*"In the counsel of many, there is wisdom. In the debate of experts, there is truth. In the synthesis of perspectives, there is progress."*

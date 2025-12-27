"""Run The Prometheus Protocol.

This script runs the complete multi-generational experiment.
"""

import os
from dotenv import load_dotenv

# Load API keys from .env
load_dotenv()

# Verify Gemini key is loaded
print("Checking API key...")
gemini_key = os.getenv("GOOGLE_API_KEY")
if gemini_key and len(gemini_key) > 10:
    print(f"  GOOGLE_API_KEY: OK ({gemini_key[:10]}...)")
else:
    print(f"  GOOGLE_API_KEY: MISSING or invalid")
    print("  Please set GOOGLE_API_KEY in .env file")
    exit(1)

print()

# Import after loading env
from alchemy_lab import AlchemyLab
from prometheus import run_prometheus, create_minimal_config

def main():
    print("=" * 60)
    print("THE PROMETHEUS PROTOCOL")
    print("=" * 60)
    print()

    # Create the environment
    env = AlchemyLab()

    # Use minimal config with Gemini only
    config = create_minimal_config()

    # Switch everything to Gemini
    config.practitioner.llm.provider = "gemini"
    config.practitioner.llm.model = "gemini-2.0-flash"

    # Update council members to use Gemini as well
    config.council.scientist.provider = "gemini"
    config.council.scientist.model = "gemini-2.0-flash"
    config.council.safety_officer.provider = "gemini"
    config.council.safety_officer.model = "gemini-2.0-flash"
    config.council.archivist.provider = "gemini"
    config.council.archivist.model = "gemini-2.0-flash"

    config.max_generations = 3  # Start with 3 generations
    config.practitioner.max_steps = 20  # Limit steps per generation
    config.practitioner.verbose = True
    config.council.verbose = True

    print(f"Running {config.max_generations} generations...")
    print(f"Max steps per generation: {config.practitioner.max_steps}")
    print(f"Using: Gemini 2.0 Flash")
    print()

    # Run the protocol
    orchestrator = run_prometheus(
        environment=env,
        config=config,
        num_generations=config.max_generations,
        verbose=True,
    )

    # Print final summary
    print("\n" + "=" * 60)
    print("FINAL KNOWLEDGE SUMMARY")
    print("=" * 60)
    print(orchestrator.get_knowledge_summary())


if __name__ == "__main__":
    main()

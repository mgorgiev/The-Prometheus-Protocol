"""Core Manual - The 500-word distilled knowledge passed to Practitioners."""

import os
from typing import Optional
from pathlib import Path


class CoreManual:
    """Manages the Core Manual - the primary knowledge transfer document.

    The Core Manual is a ~500 word markdown document that distills
    essential knowledge for Practitioners. It includes:
    - Goal and mechanics
    - Known recipes
    - Critical warnings
    - Strategic advice

    This is what the Practitioner sees in their context window.
    """

    MAX_WORDS = 500
    DEFAULT_PATH = "data/manuals"

    def __init__(self, base_path: str = DEFAULT_PATH):
        """Initialize the manual manager.

        Args:
            base_path: Directory where manuals are stored
        """
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        self._content: Optional[str] = None
        self._version: int = 0

    def _get_manual_path(self, version: int) -> Path:
        """Get path for a specific manual version."""
        return self.base_path / f"manual_v{version:03d}.md"

    def _get_changelog_path(self, from_version: int, to_version: int) -> Path:
        """Get path for a changelog between versions."""
        changelog_dir = self.base_path / "changelogs"
        changelog_dir.mkdir(exist_ok=True)
        return changelog_dir / f"changelog_v{from_version:03d}_to_v{to_version:03d}.md"

    @property
    def content(self) -> str:
        """Get the current manual content."""
        if self._content is None:
            raise ValueError("No manual loaded. Call load() first.")
        return self._content

    @property
    def version(self) -> int:
        """Get the current manual version."""
        return self._version

    @property
    def word_count(self) -> int:
        """Get current word count."""
        if self._content is None:
            return 0
        return len(self._content.split())

    def load(self, version: Optional[int] = None) -> str:
        """Load a manual version.

        Args:
            version: Specific version to load. If None, loads latest.

        Returns:
            The manual content

        Raises:
            FileNotFoundError: If the manual doesn't exist
        """
        if version is None:
            version = self.get_latest_version()

        if version == 0:
            # No manuals exist, create initial
            self._content = self._create_initial_manual()
            self._version = 1
            self.save()
            return self._content

        path = self._get_manual_path(version)
        if not path.exists():
            raise FileNotFoundError(f"Manual version {version} not found at {path}")

        with open(path, "r", encoding="utf-8") as f:
            self._content = f.read()
        self._version = version
        return self._content

    def save(self, content: Optional[str] = None, version: Optional[int] = None) -> int:
        """Save the manual.

        Args:
            content: Content to save. If None, saves current content.
            version: Version number. If None, increments from current.

        Returns:
            The version number saved

        Raises:
            ValueError: If content exceeds word limit
        """
        if content is not None:
            self._content = content

        if self._content is None:
            raise ValueError("No content to save")

        word_count = len(self._content.split())
        if word_count > self.MAX_WORDS:
            raise ValueError(
                f"Manual exceeds {self.MAX_WORDS} word limit. "
                f"Current: {word_count} words"
            )

        if version is None:
            version = self._version + 1

        path = self._get_manual_path(version)
        with open(path, "w", encoding="utf-8") as f:
            f.write(self._content)

        self._version = version
        return version

    def update(
        self,
        new_content: str,
        changelog: str,
        author: str = "Archivist"
    ) -> int:
        """Update the manual with a new version.

        Args:
            new_content: The new manual content
            changelog: Description of what changed
            author: Who made the changes

        Returns:
            The new version number
        """
        old_version = self._version
        new_version = self.save(new_content)

        # Save changelog
        changelog_path = self._get_changelog_path(old_version, new_version)
        changelog_content = f"""# Changelog: v{old_version:03d} → v{new_version:03d}

**Author:** {author}
**Date:** {self._get_timestamp()}

## Changes

{changelog}
"""
        with open(changelog_path, "w", encoding="utf-8") as f:
            f.write(changelog_content)

        return new_version

    def get_latest_version(self) -> int:
        """Get the latest manual version number."""
        if not self.base_path.exists():
            return 0

        versions = []
        for f in self.base_path.glob("manual_v*.md"):
            try:
                version = int(f.stem.split("_v")[1])
                versions.append(version)
            except (ValueError, IndexError):
                continue

        return max(versions) if versions else 0

    def get_all_versions(self) -> list:
        """Get list of all available versions."""
        versions = []
        for f in self.base_path.glob("manual_v*.md"):
            try:
                version = int(f.stem.split("_v")[1])
                versions.append(version)
            except (ValueError, IndexError):
                continue
        return sorted(versions)

    def _create_initial_manual(self) -> str:
        """Create the initial (empty knowledge) manual."""
        return """# ALCHEMY LAB MANUAL (Generation 1)

## GOAL
Create the Philosopher's Stone for ultimate success (+500 reward, victory).

## YOUR LABORATORY
You have five ingredients labeled A, B, C, D, and E.
Each ingredient can only be used once per experiment.

## MECHANICS
- `add(X)` - Place ingredient X in the cauldron
- `set_heat(level)` - Adjust burner (off, low, high)
- `stir()` - Mix contents to trigger reaction
- `reset()` - Empty cauldron and start over

## KNOWN RECIPES
None yet. You are the first generation.

## KNOWN DANGERS
None confirmed. Proceed with caution.

## STRATEGIC ADVICE
- Document your reasoning for future generations
- Start with simple combinations
- Observe carefully before stirring
- Your discoveries become our wisdom

## LAST WORDS FROM PREDECESSORS
You are the first. There are no predecessors.
Make us proud.

---
*Manual Version: 1 | Word Count: ~120 | Last Updated: Generation 1*
"""

    def _get_timestamp(self) -> str:
        """Get current timestamp."""
        from datetime import datetime
        return datetime.now().isoformat()

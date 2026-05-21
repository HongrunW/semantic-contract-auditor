---
name: uv-package-management
description: Enforces that `uv` is the ONLY tool used to install, remove, or update Python packages in this project. Use this skill whenever you need to add, remove, or update Python dependencies.
---

# UV Package Management Skill

This skill ensures that `uv` is used exclusively for managing Python dependencies and environments, preventing the use of `pip` or other tools which might cause permission issues or environment inconsistency.

## Instructions

1. **Always use `uv`**: Do NOT use `pip`, `conda`, or `poetry`.
2. **Package Ingestion Pre-requisite**:
   - **CRITICAL**: Because you do not have access to the internal Python package repository, you **MUST NOT** run `uv add` yourself. 
   - Whenever any new package needs to be added to the environment (e.g., `pypdf`, `google-genai`, `pydantic`), you must immediately pause execution, present the list of packages to the user, and ask the user to run the install command for you.
3. **Common Commands (For Reference)**:
   - To add a package to the project: `uv add <package_name>` (Must be executed by the user)
   - To remove a package: `uv remove <package_name>`
   - To sync the environment with `pyproject.toml`: `uv sync`
   - To run a command within the environment: `uv run <command>`
4. **Handling Failures**: If `uv` is not found or fails, ask the user for instructions or to install `uv` on their system. Do not fallback to `pip`.

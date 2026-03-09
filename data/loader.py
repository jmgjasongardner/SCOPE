"""
Data loading module for SCOPE.

Loads all sheets from the Excel file using Polars and provides
helper utilities for skill extraction.
"""
from pathlib import Path

import polars as pl

# Resolve the data file relative to this module's location
_DATA_DIR = Path(__file__).parent
DEFAULT_FILE = _DATA_DIR / "larger_sample_main.xlsx"

# Column names to exclude when extracting skill columns
_OWNER_SKILL_ID_COLS = {"employee_id"}
_PROJECT_SKILL_ID_COLS = {"Project Name"}


def load_data(filepath: Path | str | None = None) -> dict[str, pl.DataFrame]:
    """Load all sheets from the SCOPE Excel file.

    Args:
        filepath: Path to the Excel file. Defaults to data/larger_sample_main.xlsx.

    Returns:
        Dict with keys: owners, owner_skills, projects, project_skills, deliverables
    """
    path = Path(filepath) if filepath else DEFAULT_FILE

    return {
        "owners": pl.read_excel(path, sheet_name="Owners"),
        "owner_skills": pl.read_excel(path, sheet_name="OwnerSkills"),
        "projects": pl.read_excel(path, sheet_name="Project Sample Data"),
        "project_skills": pl.read_excel(path, sheet_name="ProjectSkills"),
        "deliverables": pl.read_excel(path, sheet_name="Project Deliverables"),
    }


def get_all_skills(owner_skills_df: pl.DataFrame, project_skills_df: pl.DataFrame) -> list[str]:
    """Extract and return the sorted union of skill column names from both DataFrames."""
    owner_cols = set(owner_skills_df.columns) - _OWNER_SKILL_ID_COLS
    project_cols = set(project_skills_df.columns) - _PROJECT_SKILL_ID_COLS
    return sorted(owner_cols | project_cols)


def get_service_areas(owners_df: pl.DataFrame, projects_df: pl.DataFrame) -> list[str]:
    """Return sorted list of unique service areas across owners and projects."""
    owner_areas = owners_df["Service Area"].drop_nulls().unique().to_list()
    project_areas = projects_df["Service Area"].drop_nulls().unique().to_list()
    return sorted(set(owner_areas) | set(project_areas))

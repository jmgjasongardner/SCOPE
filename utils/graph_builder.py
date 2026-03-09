"""
Network graph construction for SCOPE.

Builds Cytoscape-compatible element lists (nodes + edges) from the loaded
data, applying all active filters.

Filter logic:
- service_area: exact match on owner/project Service Area column
- min_rating: only include edges where skill rating >= threshold
- search: restrict graph to nodes whose label contains the search term
           *plus* all their 1-hop neighbors (so searching "Python" shows
           the skill node and every owner/project connected to it)
- show_owners / show_projects / show_skills: toggle entire node categories
"""
from __future__ import annotations

from typing import Any

import polars as pl

from data.loader import get_all_skills


def build_network_elements(
    data: dict[str, pl.DataFrame],
    filters: dict[str, Any] | None = None,
) -> list[dict]:
    """Build Cytoscape element list from loaded data and active filters.

    Args:
        data: Dict returned by loader.load_data().
        filters: Optional dict with keys:
            min_rating (int|float), service_area (str|None),
            search (str|None), show_owners (bool), show_projects (bool),
            show_skills (bool)

    Returns:
        List of Cytoscape element dicts: [{'data': {...}, 'classes': '...'}, ...]
    """
    if filters is None:
        filters = {}

    min_rating: float = float(filters.get("min_rating") or 0)
    service_area: str | None = filters.get("service_area") or None
    search: str = (filters.get("search") or "").lower().strip()
    show_owners: bool = bool(filters.get("show_owners", True))
    show_projects: bool = bool(filters.get("show_projects", True))
    show_skills: bool = bool(filters.get("show_skills", True))

    all_skills = get_all_skills(data["owner_skills"], data["project_skills"])

    # ── Phase 1: determine which owners / projects pass the SA filter ─────────
    owner_rows: list[dict] = []
    if show_owners:
        for row in data["owners"].iter_rows(named=True):
            if service_area and row.get("Service Area") != service_area:
                continue
            owner_rows.append(row)

    project_rows: list[dict] = []
    if show_projects:
        for idx, row in enumerate(data["projects"].iter_rows(named=True)):
            if service_area and row.get("Service Area") != service_area:
                continue
            project_rows.append({**row, "_idx": idx})

    # Build lookup: employee_id → owner_skills_row
    owner_skills_by_id: dict[Any, dict] = {
        row["employee_id"]: row
        for row in data["owner_skills"].iter_rows(named=True)
    }

    # Build lookup: project index → project_skills_row
    project_skills_by_idx: dict[int, dict] = {
        idx: row
        for idx, row in enumerate(data["project_skills"].iter_rows(named=True))
    }

    # ── Phase 2: build candidate edges (before search filtering) ──────────────
    # We track which skills are actually connected so orphan skill nodes are
    # never shown.
    connected_skills: set[str] = set()
    candidate_edges: list[dict] = []

    if show_skills:
        # Owner → Skill edges
        if show_owners:
            for owner in owner_rows:
                eid = owner["ID #"]
                skills_row = owner_skills_by_id.get(eid)
                if skills_row is None:
                    continue
                owner_node_id = f"owner_{eid}"
                for skill in all_skills:
                    rating = skills_row.get(skill)
                    if rating is not None and float(rating) >= min_rating:
                        candidate_edges.append({
                            "data": {
                                "id": f"e_{owner_node_id}_skill_{skill}",
                                "source": owner_node_id,
                                "target": f"skill_{skill}",
                                "weight": float(rating),
                                "type": "owner_skill",
                            }
                        })
                        connected_skills.add(skill)

        # Project → Skill edges
        if show_projects:
            for project in project_rows:
                idx = project["_idx"]
                skills_row = project_skills_by_idx.get(idx)
                if skills_row is None:
                    continue
                project_node_id = f"project_{idx}"
                for skill in all_skills:
                    rating = skills_row.get(skill)
                    if rating is not None and float(rating) >= min_rating:
                        candidate_edges.append({
                            "data": {
                                "id": f"e_{project_node_id}_skill_{skill}",
                                "source": project_node_id,
                                "target": f"skill_{skill}",
                                "weight": float(rating),
                                "type": "project_skill",
                            }
                        })
                        connected_skills.add(skill)

    # ── Phase 3: build candidate nodes ───────────────────────────────────────
    candidate_nodes: list[dict] = []

    for owner in owner_rows:
        eid = owner["ID #"]
        candidate_nodes.append({
            "data": {
                "id": f"owner_{eid}",
                "label": owner.get("Employee Last Name") or str(eid),
                "type": "owner",
                "service_area": owner.get("Service Area") or "",
                "job_title": owner.get("Job Title") or "",
                # Serialize all fields as strings for the detail panel
                "full_data": _serialize_row(owner),
            },
            "classes": "owner",
        })

    for project in project_rows:
        idx = project["_idx"]
        candidate_nodes.append({
            "data": {
                "id": f"project_{idx}",
                "label": project.get("Title") or f"Project {idx}",
                "type": "project",
                "service_area": project.get("Service Area") or "",
                "full_data": _serialize_row(project),
            },
            "classes": "project",
        })

    if show_skills:
        for skill in all_skills:
            if skill not in connected_skills:
                continue
            candidate_nodes.append({
                "data": {
                    "id": f"skill_{skill}",
                    "label": skill,
                    "type": "skill",
                },
                "classes": "skill",
            })

    # ── Phase 4: apply search filter (1-hop neighborhood) ────────────────────
    if search:
        # Nodes whose label matches the search term
        matching_ids: set[str] = {
            n["data"]["id"]
            for n in candidate_nodes
            if search in n["data"]["label"].lower()
        }

        # Expand to include all direct neighbors via candidate edges
        neighbor_ids: set[str] = set()
        for edge in candidate_edges:
            src = edge["data"]["source"]
            tgt = edge["data"]["target"]
            if src in matching_ids:
                neighbor_ids.add(tgt)
            if tgt in matching_ids:
                neighbor_ids.add(src)

        keep_ids = matching_ids | neighbor_ids

        candidate_nodes = [n for n in candidate_nodes if n["data"]["id"] in keep_ids]
        candidate_edges = [
            e for e in candidate_edges
            if e["data"]["source"] in keep_ids and e["data"]["target"] in keep_ids
        ]

    return candidate_nodes + candidate_edges


def get_owner_skills_for_sidebar(
    owner_id: Any,
    data: dict[str, pl.DataFrame],
    min_rating: float = 0,
) -> list[tuple[str, float]]:
    """Return (skill_name, rating) pairs for an owner, sorted by rating desc."""
    owner_skills_by_id = {
        row["employee_id"]: row
        for row in data["owner_skills"].iter_rows(named=True)
    }
    all_skills = get_all_skills(data["owner_skills"], data["project_skills"])
    row = owner_skills_by_id.get(owner_id)
    if row is None:
        return []
    result = []
    for skill in all_skills:
        rating = row.get(skill)
        if rating is not None and float(rating) >= min_rating:
            result.append((skill, float(rating)))
    return sorted(result, key=lambda x: -x[1])


def get_project_skills_for_sidebar(
    project_idx: int,
    data: dict[str, pl.DataFrame],
    min_rating: float = 0,
) -> list[tuple[str, float]]:
    """Return (skill_name, rating) pairs for a project, sorted by rating desc."""
    all_skills = get_all_skills(data["owner_skills"], data["project_skills"])
    rows = list(data["project_skills"].iter_rows(named=True))
    if project_idx >= len(rows):
        return []
    row = rows[project_idx]
    result = []
    for skill in all_skills:
        rating = row.get(skill)
        if rating is not None and float(rating) >= min_rating:
            result.append((skill, float(rating)))
    return sorted(result, key=lambda x: -x[1])


def get_skill_owners(
    skill_name: str,
    data: dict[str, pl.DataFrame],
    min_rating: float = 0,
) -> list[tuple[str, float]]:
    """Return (owner_label, rating) pairs for all owners who have the given skill."""
    owner_by_id = {
        row["ID #"]: row
        for row in data["owners"].iter_rows(named=True)
    }
    result = []
    for row in data["owner_skills"].iter_rows(named=True):
        rating = row.get(skill_name)
        if rating is not None and float(rating) >= min_rating:
            eid = row["employee_id"]
            owner = owner_by_id.get(eid)
            label = owner.get("Employee Last Name", str(eid)) if owner else str(eid)
            result.append((label, float(rating)))
    return sorted(result, key=lambda x: -x[1])


def get_skill_projects(
    skill_name: str,
    data: dict[str, pl.DataFrame],
    min_rating: float = 0,
) -> list[tuple[str, float]]:
    """Return (project_title, rating) pairs for all projects that require the given skill."""
    projects_list = data["projects"].iter_rows(named=True)
    result = []
    for idx, (project, skills_row) in enumerate(
        zip(projects_list, data["project_skills"].iter_rows(named=True))
    ):
        rating = skills_row.get(skill_name)
        if rating is not None and float(rating) >= min_rating:
            title = project.get("Title") or f"Project {idx}"
            result.append((title, float(rating)))
    return sorted(result, key=lambda x: -x[1])


# ── Helpers ──────────────────────────────────────────────────────────────────

def _serialize_row(row: dict) -> dict[str, str]:
    """Convert a Polars row dict to all-string values for JSON serialization."""
    return {
        k: str(v) if v is not None else ""
        for k, v in row.items()
        if not k.startswith("_")  # exclude internal keys like _idx
    }

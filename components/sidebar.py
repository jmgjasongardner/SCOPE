"""
Detail panel (sidebar) component.

Renders context-sensitive details when a node is clicked in the network graph.
"""
from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import html

from utils.graph_builder import (
    get_owner_skills_for_sidebar,
    get_project_skills_for_sidebar,
    get_skill_owners,
    get_skill_projects,
)


def create() -> html.Div:
    """Return the empty sidebar container (populated by callback)."""
    return html.Div(
        id="detail-panel",
        children=_placeholder(),
        className="detail-panel",
    )


def _placeholder() -> list:
    return [
        html.Div([
            html.I(className="text-muted"),
            html.P(
                "Click any node in the network to see details here.",
                className="text-muted text-center mt-4",
            ),
        ])
    ]


# ── Public render functions (called by app.py callback) ──────────────────────

def render_owner(node_data: dict, data: dict, min_rating: float = 0) -> list:
    """Render detail panel for an owner node."""
    full = node_data.get("full_data", {})
    owner_id = _parse_owner_id(node_data["id"])

    skills = get_owner_skills_for_sidebar(owner_id, data, min_rating)

    # Key metadata fields to display
    info_rows = [
        ("Service Area", full.get("Service Area")),
        ("Job Title", full.get("Job Title")),
        ("Manager", full.get("Manager")),
        ("Date of Hire", full.get("Date of Hire")),
        ("Experience", full.get("Total Years of Professional Experience")),
        ("Education", full.get("Bachelors Area of Study") or full.get("Degree Type")),
    ]

    return [
        _panel_title(node_data.get("label", "Owner"), "owner", "primary"),
        _info_table(info_rows),
        html.Hr(),
        html.H6(f"Skills ({len(skills)})", className="fw-bold mt-2"),
        _skill_badge_list(skills) if skills else html.P("No skills above threshold.", className="text-muted small"),
    ]


def render_project(node_data: dict, data: dict, min_rating: float = 0) -> list:
    """Render detail panel for a project node."""
    full = node_data.get("full_data", {})
    project_idx = _parse_project_idx(node_data["id"])

    skills = get_project_skills_for_sidebar(project_idx, data, min_rating)

    info_rows = [
        ("Service Area", full.get("Service Area")),
        ("Client", full.get("ZYXClient")),
        ("Agency", full.get("Customer Agency")),
        ("Period", full.get("Period of Performance")),
        ("Contract Type", full.get("ContractType ")),
        ("Offering", full.get("Offering")),
        ("Type of Work", full.get("Type of Work")),
    ]

    return [
        _panel_title(node_data.get("label", "Project"), "project", "success"),
        _info_table(info_rows),
        # Show context/objective if available
        *_optional_text("Context", full.get("Context")),
        *_optional_text("Objective", full.get("Objective")),
        html.Hr(),
        html.H6(f"Required Skills ({len(skills)})", className="fw-bold mt-2"),
        _skill_badge_list(skills) if skills else html.P("No skills above threshold.", className="text-muted small"),
    ]


def render_skill(node_data: dict, data: dict, min_rating: float = 0) -> list:
    """Render detail panel for a skill node."""
    skill_name = node_data.get("label", "")

    owners = get_skill_owners(skill_name, data, min_rating)
    projects = get_skill_projects(skill_name, data, min_rating)

    owner_badges = [_connection_badge(name, rating, "primary") for name, rating in owners] \
        or [html.P("None above threshold.", className="text-muted small")]
    project_badges = [_connection_badge(title, rating, "success") for title, rating in projects] \
        or [html.P("None above threshold.", className="text-muted small")]

    return [
        _panel_title(skill_name, "skill", "warning"),
        dbc.Row([
            dbc.Col(html.Div([
                html.H6(f"Owners ({len(owners)})", className="fw-bold"),
                *owner_badges,
            ]), md=6),
            dbc.Col(html.Div([
                html.H6(f"Projects ({len(projects)})", className="fw-bold"),
                *project_badges,
            ]), md=6),
        ]),
    ]


# ── Private helpers ───────────────────────────────────────────────────────────

def _panel_title(label: str, node_type: str, color: str) -> dbc.Card:
    type_labels = {"owner": "Owner", "project": "Project", "skill": "Skill"}
    return dbc.Card(
        dbc.CardBody([
            html.Small(type_labels.get(node_type, node_type).upper(), className=f"text-{color} fw-bold"),
            html.H5(label, className="mb-0 mt-1"),
        ]),
        className=f"border-{color} border-start border-4 mb-3 shadow-sm",
    )


def _info_table(rows: list[tuple[str, Any]]) -> dbc.Table:
    """Render a compact key-value table, skipping empty values."""
    table_rows = [
        html.Tr([html.Td(k, className="text-muted small pe-3 fw-semibold"), html.Td(str(v), className="small")])
        for k, v in rows
        if v and str(v).strip() and str(v) != "None"
    ]
    if not table_rows:
        return html.P("No additional info.", className="text-muted small")
    return dbc.Table(html.Tbody(table_rows), bordered=False, size="sm", className="mb-0")


def _skill_badge_list(skills: list[tuple[str, float]]) -> html.Div:
    """Render skill name + star rating badges."""
    return html.Div([
        _connection_badge(name, rating, "warning")
        for name, rating in skills
    ], className="d-flex flex-wrap gap-1 mt-1")


def _connection_badge(label: str, rating: float, color: str) -> dbc.Badge:
    stars = "★" * int(rating) + "☆" * (5 - int(rating))
    return dbc.Badge(
        f"{label}  {stars}",
        color=color,
        text_color="dark" if color == "warning" else "light",
        className="fs-xs fw-normal p-1 mb-1",
        style={"fontSize": "0.72rem"},
    )


def _optional_text(title: str, text: str | None) -> list:
    if not text or not text.strip() or text == "None":
        return []
    return [
        html.Hr(className="my-2"),
        html.P(html.Strong(title + ": "), className="mb-0 small"),
        html.P(text, className="small text-secondary"),
    ]


def _parse_owner_id(node_id: str) -> Any:
    """Extract the numeric owner ID from 'owner_103' → 103."""
    try:
        raw = node_id.removeprefix("owner_")
        return int(raw)
    except ValueError:
        return node_id.removeprefix("owner_")


def _parse_project_idx(node_id: str) -> int:
    return int(node_id.removeprefix("project_"))

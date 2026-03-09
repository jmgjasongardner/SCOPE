"""Filter panel component."""
import dash_bootstrap_components as dbc
from dash import dcc, html


def create(service_areas: list[str] | None = None) -> html.Div:
    """Return the left-side filter panel."""
    sa_options = [{"label": sa, "value": sa} for sa in (service_areas or [])]

    return html.Div([
        html.H6("Filters", className="fw-bold text-uppercase text-muted mb-3"),

        # ── Search ─────────────────────────────────────────────────────────
        _section("Search", [
            dbc.Input(
                id="search-input",
                placeholder="Owner, project, or skill…",
                type="text",
                debounce=True,
                size="sm",
            ),
            html.Small(
                "Shows the matching node(s) and their direct connections.",
                className="text-muted",
            ),
        ]),

        # ── Minimum skill rating ────────────────────────────────────────────
        _section("Min. Skill Rating", [
            dcc.Slider(
                id="skill-rating-slider",
                min=0, max=5, step=1,
                value=0,
                marks={i: str(i) for i in range(6)},
                tooltip={"placement": "bottom", "always_visible": False},
            ),
        ]),

        # ── Service Area ────────────────────────────────────────────────────
        _section("Service Area", [
            dcc.Dropdown(
                id="service-area-dropdown",
                options=sa_options,
                placeholder="All areas",
                clearable=True,
            ),
        ]),

        # ── Show / Hide node types ──────────────────────────────────────────
        _section("Show Node Types", [
            dbc.Checklist(
                id="node-type-toggles",
                options=[
                    {"label": " Owners", "value": "owners"},
                    {"label": " Projects", "value": "projects"},
                    {"label": " Skills", "value": "skills"},
                ],
                value=["owners", "projects", "skills"],
                switch=True,
            ),
        ]),

        # ── Reset button ────────────────────────────────────────────────────
        dbc.Button(
            "Reset Filters",
            id="reset-filters-btn",
            color="secondary",
            outline=True,
            size="sm",
            className="w-100 mt-2",
        ),
    ], className="filter-panel p-3")


def _section(title: str, children: list) -> html.Div:
    return html.Div([
        html.Label(title, className="form-label fw-semibold small mb-1"),
        *children,
    ], className="filter-section mb-3")

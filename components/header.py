"""App header component."""
import dash_bootstrap_components as dbc
from dash import html


def create(n_owners: int = 0, n_projects: int = 0, n_skills: int = 0) -> dbc.Card:
    """Return the top header bar with title and quick stats."""
    return dbc.Card(
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.H2(
                        [
                            html.Span("SCOPE", className="text-primary fw-bold"),
                            html.Span(
                                " – Skills, Capabilities, Owners & Projects Explorer",
                                className="text-muted fs-5",
                            ),
                        ],
                        className="mb-1",
                    ),
                    html.P(
                        "Click any node in the network to explore its connections.",
                        className="text-muted mb-0 small",
                    ),
                ], md=8),
                dbc.Col([
                    dbc.Row([
                        _stat_badge(str(n_owners), "Owners", "primary"),
                        _stat_badge(str(n_projects), "Projects", "success"),
                        _stat_badge(str(n_skills), "Skills", "warning"),
                    ], className="g-2 justify-content-end"),
                ], md=4, className="d-flex align-items-center"),
            ]),
        ]),
        className="mb-2 shadow-sm",
    )


def _stat_badge(value: str, label: str, color: str) -> dbc.Col:
    return dbc.Col(
        dbc.Card(
            dbc.CardBody([
                html.H4(value, className=f"text-{color} mb-0 fw-bold"),
                html.Small(label, className="text-muted"),
            ], className="text-center py-2 px-3"),
            className="border-0 bg-light",
        ),
        xs="auto",
    )

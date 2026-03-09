"""
SCOPE – Skills, Capabilities, Owners & Projects Explorer
=========================================================
Main Dash application entry point.

Run with:
    python app.py
Then open http://localhost:8050 in your browser.
"""
import dash
import dash_bootstrap_components as dbc
from dash import Input, Output, State, dash_table, dcc, html

from components import filters as filter_component
from components import header as header_component
from components import network as network_component
from components import sidebar as sidebar_component
from data.loader import get_all_skills, get_service_areas, load_data
from utils.graph_builder import build_network_elements

# ── Load data once at startup ─────────────────────────────────────────────────
DATA = load_data()
SERVICE_AREAS = get_service_areas(DATA["owners"], DATA["projects"])
ALL_SKILLS = get_all_skills(DATA["owner_skills"], DATA["project_skills"])

N_OWNERS = len(DATA["owners"])
N_PROJECTS = len(DATA["projects"])
N_SKILLS = len(ALL_SKILLS)

# ── Initialize Dash app ───────────────────────────────────────────────────────
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.BOOTSTRAP],
    title="SCOPE",
    suppress_callback_exceptions=True,
)
server = app.server  # expose Flask server for production deployment

# ── Layout ────────────────────────────────────────────────────────────────────
app.layout = dbc.Container(
    [
        # Header row
        dbc.Row(dbc.Col(header_component.create(N_OWNERS, N_PROJECTS, N_SKILLS)), className="mt-3"),

        # Main content row
        dbc.Row(
            [
                # Left: filter panel
                dbc.Col(
                    filter_component.create(SERVICE_AREAS),
                    md=2,
                    className="pe-1",
                ),

                # Center: network / table view
                dbc.Col(
                    [
                        dcc.Tabs(
                            id="view-tabs",
                            value="network",
                            children=[
                                dcc.Tab(label="Network View", value="network"),
                                dcc.Tab(label="Table View", value="table"),
                            ],
                            className="mb-2",
                        ),
                        html.Div(id="main-view"),
                    ],
                    md=7,
                    className="px-1",
                ),

                # Right: detail sidebar
                dbc.Col(
                    sidebar_component.create(),
                    md=3,
                    className="ps-1",
                ),
            ],
            className="mt-1 g-2",
        ),
    ],
    fluid=True,
    className="pb-4",
)

# ── Callbacks ─────────────────────────────────────────────────────────────────

@app.callback(
    Output("main-view", "children"),
    Input("view-tabs", "value"),
)
def render_view(tab: str):
    """Switch between network and table views."""
    if tab == "network":
        return network_component.create()
    return _build_table_view()


@app.callback(
    Output("network-graph", "elements"),
    Output("graph-status", "children"),
    Input("skill-rating-slider", "value"),
    Input("service-area-dropdown", "value"),
    Input("search-input", "value"),
    Input("node-type-toggles", "value"),
)
def update_network(min_rating, service_area, search, node_types):
    """Rebuild the network graph whenever any filter changes."""
    toggles = node_types or []
    active_filters = {
        "min_rating": min_rating or 0,
        "service_area": service_area,
        "search": search,
        "show_owners": "owners" in toggles,
        "show_projects": "projects" in toggles,
        "show_skills": "skills" in toggles,
    }

    elements = build_network_elements(DATA, active_filters)

    # Count node types for status label
    nodes = [e for e in elements if "source" not in e["data"]]
    edges = [e for e in elements if "source" in e["data"]]
    n_owners = sum(1 for n in nodes if n["data"].get("type") == "owner")
    n_projects = sum(1 for n in nodes if n["data"].get("type") == "project")
    n_skills = sum(1 for n in nodes if n["data"].get("type") == "skill")
    status = (
        f"{n_owners} owners · {n_projects} projects · {n_skills} skills · {len(edges)} connections"
    )

    return elements, status


@app.callback(
    Output("detail-panel", "children"),
    Input("network-graph", "tapNodeData"),
    State("skill-rating-slider", "value"),
)
def update_sidebar(node_data, min_rating):
    """Update the detail panel when a node is tapped/clicked."""
    if node_data is None:
        return [html.P("Click any node to see details.", className="text-muted text-center mt-4")]

    node_type = node_data.get("type")
    mr = float(min_rating or 0)

    if node_type == "owner":
        return sidebar_component.render_owner(node_data, DATA, mr)
    if node_type == "project":
        return sidebar_component.render_project(node_data, DATA, mr)
    if node_type == "skill":
        return sidebar_component.render_skill(node_data, DATA, mr)

    return [html.P("Unknown node type.", className="text-muted")]


@app.callback(
    Output("skill-rating-slider", "value"),
    Output("service-area-dropdown", "value"),
    Output("search-input", "value"),
    Output("node-type-toggles", "value"),
    Input("reset-filters-btn", "n_clicks"),
    prevent_initial_call=True,
)
def reset_filters(_):
    """Reset all filters to their defaults."""
    return 0, None, "", ["owners", "projects", "skills"]


# ── Table view builder ────────────────────────────────────────────────────────

def _polars_to_display_records(df) -> tuple[list[dict], list[str]]:
    """Convert a Polars DataFrame to (records, columns) with all values as strings."""
    cols = df.columns
    records = [
        {c: (str(v) if v is not None else "") for c, v in row.items()}
        for row in df.iter_rows(named=True)
    ]
    return records, cols


def _build_table_view() -> html.Div:
    """Build the three-tab table view (Owners, Projects, Skills)."""

    def _datatable(df, table_id: str) -> dash_table.DataTable:
        records, cols = _polars_to_display_records(df)
        return dash_table.DataTable(
            id=table_id,
            columns=[{"name": c, "id": c} for c in cols],
            data=records,
            page_size=15,
            filter_action="native",
            sort_action="native",
            style_table={"overflowX": "auto"},
            style_cell={"fontSize": "12px", "padding": "4px 8px", "maxWidth": "200px", "overflow": "hidden", "textOverflow": "ellipsis"},
            style_header={"fontWeight": "bold", "backgroundColor": "#f8f9fa"},
            style_data_conditional=[
                {"if": {"row_index": "odd"}, "backgroundColor": "#fbfcfe"},
            ],
            tooltip_data=[
                {col: {"value": str(row[col]), "type": "markdown"} for col in cols}
                for row in records
            ],
            tooltip_duration=None,
        )

    return html.Div([
        dcc.Tabs([
            dcc.Tab(label=f"Owners ({N_OWNERS})", children=_datatable(owners_df, "tbl-owners")),
            dcc.Tab(label=f"Projects ({N_PROJECTS})", children=_datatable(projects_df, "tbl-projects")),
            dcc.Tab(label=f"Skills ({N_SKILLS})", children=_datatable(skills_df, "tbl-skills")),
        ]),
    ], className="table-view-container")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8050)

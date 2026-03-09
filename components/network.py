"""Network graph (Cytoscape) component."""
import dash_cytoscape as cyto
from dash import html

# Load extra layouts (cola requires this call)
cyto.load_extra_layouts()

# ── Cytoscape stylesheet ──────────────────────────────────────────────────────
STYLESHEET = [
    # Owner nodes – blue circles
    {
        "selector": ".owner",
        "style": {
            "background-color": "#4A90E2",
            "label": "data(label)",
            "shape": "ellipse",
            "width": 55,
            "height": 55,
            "font-size": "9px",
            "text-valign": "center",
            "text-halign": "center",
            "color": "#fff",
            "text-outline-width": 1.5,
            "text-outline-color": "#2c5f9e",
            "text-wrap": "wrap",
            "text-max-width": 50,
        },
    },
    # Project nodes – green rectangles
    {
        "selector": ".project",
        "style": {
            "background-color": "#5cb85c",
            "label": "data(label)",
            "shape": "rectangle",
            "width": 75,
            "height": 45,
            "font-size": "8px",
            "text-valign": "center",
            "text-halign": "center",
            "color": "#fff",
            "text-outline-width": 1.5,
            "text-outline-color": "#3d7a3d",
            "text-wrap": "wrap",
            "text-max-width": 68,
        },
    },
    # Skill nodes – orange triangles
    {
        "selector": ".skill",
        "style": {
            "background-color": "#F5A623",
            "label": "data(label)",
            "shape": "triangle",
            "width": 50,
            "height": 50,
            "font-size": "8px",
            "text-valign": "bottom",
            "text-halign": "center",
            "text-margin-y": 4,
            "color": "#333",
            "text-outline-width": 1,
            "text-outline-color": "#fff",
            "text-wrap": "wrap",
            "text-max-width": 60,
        },
    },
    # Edges
    {
        "selector": "edge",
        "style": {
            "width": "mapData(weight, 1, 5, 1, 4)",
            "line-color": "#cccccc",
            "opacity": 0.6,
            "curve-style": "bezier",
        },
    },
    # Owner→skill edges slightly blue
    {
        "selector": "edge[type='owner_skill']",
        "style": {"line-color": "#a8c8f0"},
    },
    # Project→skill edges slightly green
    {
        "selector": "edge[type='project_skill']",
        "style": {"line-color": "#b5dab5"},
    },
    # Selected node
    {
        "selector": ":selected",
        "style": {
            "border-width": 4,
            "border-color": "#FFD700",
            "border-opacity": 1,
            "background-color": "#FFD700",
            "color": "#000",
            "text-outline-color": "#FFD700",
            "z-index": 9999,
        },
    },
    # Highlighted neighborhood (class added by callback)
    {
        "selector": ".highlighted",
        "style": {
            "border-width": 3,
            "border-color": "#FF6B35",
            "opacity": 1,
        },
    },
    {
        "selector": ".faded",
        "style": {"opacity": 0.2},
    },
]

# ── Layout configuration ──────────────────────────────────────────────────────
LAYOUT = {
    "name": "cose",
    "animate": False,           # faster initial render
    "nodeRepulsion": 10000,
    "idealEdgeLength": 120,
    "edgeElasticity": 100,
    "nestingFactor": 1.2,
    "gravity": 1,
    "numIter": 1000,
    "randomize": False,
    "componentSpacing": 80,
}


def create() -> html.Div:
    """Return the Cytoscape network graph wrapped in a container div."""
    return html.Div([
        cyto.Cytoscape(
            id="network-graph",
            elements=[],
            style={"width": "100%", "height": "620px"},
            layout=LAYOUT,
            stylesheet=STYLESHEET,
            responsive=True,
            minZoom=0.2,
            maxZoom=3,
            userZoomingEnabled=True,
            userPanningEnabled=True,
            boxSelectionEnabled=False,
        ),
        html.Div(
            id="graph-status",
            className="text-muted small text-end mt-1",
        ),
    ], id="network-container")

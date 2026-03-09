# SCOPE - Skills, Capabilities, Owners, and Projects Explorer

## Project Context

You are building SCOPE (Skills, Capabilities, Owners, and Projects Explorer/Engine/Encyclopedia) - an interactive workforce intelligence tool for Technomics. This is an internal application that will help ~400 employees discover connections between:

- **Owners** (employees/people)
- **Projects** (work engagements)  
- **Skills & Capabilities** (technical and domain expertise)

The primary innovation is **network visualization** - users can click any Owner/Project/Skill and see its entire ecosystem of connections. This goes far beyond simple filtering to enable true discovery of organizational relationships.

### Why This Matters
- Current tools (Microsoft Lists) only support tabular filtering
- SCOPE reveals **hidden connections** (e.g., "who else has worked on similar projects?")
- Enables strategic workforce planning and resource discovery
- Professional, modern interface that reflects organizational capabilities

## Development Environment

### Current Phase: Home Computer Prototype
- Working with `larger_sample_main.xlsx` (25 owners, 20 projects, 39 skills)
- No authentication or external data connections needed
- Pure local file-based development

### Future Phase: Work Computer Deployment (NOT in this project)
The user will manually:
- Transfer code to work computer
- Connect to SharePoint/company data sources
- Add Microsoft SSO authentication
- Deploy to company Shiny server

**This project focuses ONLY on building the core application with sample data.**

## Technical Stack

### Core Framework
- **Plotly Dash** - Web application framework (built on Flask + React)
- **Python 3.11**

### Key Libraries
```
dash>=2.14.0
dash-cytoscape>=1.0.0          # Network graph visualization
dash-bootstrap-components>=1.5.0  # Professional styling
polars>=1.20.0                 # High-performance data manipulation
openpyxl>=3.1.0               # Excel file reading
plotly>=5.18.0                # Integrated with Dash
```

### Why Polars over Pandas?
1. **Faster performance** - 5-10x faster for typical operations on your dataset size
2. **Better memory efficiency** - important when scaling to 400 employees
3. **Modern API** - cleaner, more consistent syntax
4. **Native lazy evaluation** - optimizes query plans automatically
5. **Better type handling** - stricter type system catches errors earlier
6. **Python 3.11 optimized** - takes advantage of latest Python performance improvements

### Why Plotly Dash?
1. **Best-in-class network visualization** via dash-cytoscape
2. **Explicit callback system** - perfect control over complex interactions
3. **Production-ready** - used by enterprises for internal tools
4. **Extensive component library** - 100+ pre-built components
5. **Full customization** - can add custom CSS/JS when needed
6. **Proven reliability** - mature framework (since 2017)

## Project Structure

Create this directory structure:

```
scope/
├── app.py                    # Main Dash application
├── data/
│   ├── loader.py            # Data loading functions
│   └── larger_sample_main.xlsx  # Sample data file
├── components/
│   ├── __init__.py
│   ├── network.py           # Network graph component
│   ├── sidebar.py           # Detail panel sidebar
│   ├── filters.py           # Filter controls
│   └── header.py            # App header
├── assets/
│   └── custom.css           # Custom styling
├── utils/
│   ├── __init__.py
│   └── graph_builder.py     # Network graph construction logic
├── requirements.txt         # Python dependencies
└── README.md               # Documentation
```

## Core Features to Implement

### 1. Network Visualization (PRIMARY FEATURE)
- **Interactive network graph** showing Owners, Projects, and Skills as nodes
- **Click interaction**: Click any node → highlight connections + update detail panel
- **Hover tooltips**: Show quick info on hover
- **Visual differentiation**: 
  - Owners = circles (blue)
  - Projects = squares (green)
  - Skills = triangles (orange)
- **Edge connections**: Lines show relationships (owner→skill, project→skill)
- **Layout**: Use cola/cose layout for readable spacing
- **Zoom/pan**: Allow users to navigate large networks

### 2. Detail Panel (SIDEBAR)
When a node is clicked:
- **Owner details**: Name, title, service area, experience, skills (with ratings)
- **Project details**: Name, client, period, required skills (with ratings)
- **Skill details**: Name, list of owners who have it, projects that need it

### 3. Filtering Controls
- **Skill rating filter**: Slider 0-5 (e.g., "show only skills rated 3+")
- **Service area filter**: Dropdown to filter by department
- **Search box**: Find specific owner/project/skill by name
- **Node type toggles**: Show/hide Owners, Projects, Skills independently

### 4. Multi-View Support
- **Network View** (default): Interactive graph
- **Table View**: Fallback for users who prefer tabular data
  - Separate tabs for Owners, Projects, Skills
  - Sortable, filterable DataTables

## Data Structure

### Input Files (larger_sample_main.xlsx)

**Owners Sheet:**
- Columns: Employee Last Name, ID #, Service Area, Job Title, Manager, Date of Hire, Education, Certifications, etc.
- 25 sample employees

**OwnerSkills Sheet:**
- Columns: employee_id, [skill columns with 0-5 ratings]
- Ratings: 1-5 (expertise level), NaN (doesn't have skill)

**ProjectSkills Sheet:**
- Columns: Project Name, [skill columns with 0-5 ratings]
- Ratings: 1-5 (required expertise), NaN (not required)

**Project Sample Data Sheet:**
- Columns: Title, Service Area, Client, Period of Performance, Contract Type, Staff, etc.
- 20 sample projects

**Project Deliverables Sheet:**
- Optional: Can be shown in project details
- Links deliverables to projects

### Data Model

```python
# Nodes in the network graph
{
    'id': 'owner_103',  # or 'project_1', 'skill_Python'
    'label': 'Brian Jones',
    'type': 'owner',  # or 'project', 'skill'
    'data': {...}  # Full record from spreadsheet
}

# Edges in the network graph
{
    'source': 'owner_103',
    'target': 'skill_Python',
    'weight': 4.0,  # Skill rating
    'type': 'owner_skill'  # or 'project_skill'
}
```

## Implementation Steps

### Step 1: Setup and Data Loading

1. Create project directory structure
2. Install dependencies: `pip install -r requirements.txt`
3. Create `data/loader.py`:
   - Function to load all Excel sheets
   - Function to parse owners with their skills
   - Function to parse projects with their skills
   - Return clean DataFrames

```python
# data/loader.py structure
import polars as pl

def load_data(filepath='data/larger_sample_main.xlsx'):
    """Load all data from Excel file"""
    owners = pl.read_excel(filepath, sheet_name='Owners')
    owner_skills = pl.read_excel(filepath, sheet_name='OwnerSkills')
    projects = pl.read_excel(filepath, sheet_name='Project Sample Data')
    project_skills = pl.read_excel(filepath, sheet_name='ProjectSkills')
    deliverables = pl.read_excel(filepath, sheet_name='Project Deliverables')
    
    return {
        'owners': owners,
        'owner_skills': owner_skills,
        'projects': projects,
        'project_skills': project_skills,
        'deliverables': deliverables
    }

def get_all_skills(owner_skills_df, project_skills_df):
    """Extract unique skill names from both dataframes"""
    # Get column names excluding 'employee_id' or 'Project Name'
    owner_cols = set(owner_skills_df.columns) - {'employee_id'}
    project_cols = set(project_skills_df.columns) - {'Project Name'}
    return sorted(owner_cols | project_cols)
```

### Step 2: Build Network Graph Logic

4. Create `utils/graph_builder.py`:
   - Function to construct nodes (owners, projects, skills)
   - Function to construct edges (owner→skill, project→skill)
   - Apply filters (skill rating threshold, service area, etc.)

```python
# utils/graph_builder.py structure
import polars as pl

def build_network_elements(data, filters=None):
    """
    Build Cytoscape elements (nodes + edges) from data
    
    Args:
        data: Dict with 'owners', 'owner_skills', 'projects', 'project_skills'
        filters: Dict with 'min_rating', 'service_area', 'search', 'show_owners', 
                'show_projects', 'show_skills'
    
    Returns:
        List of Cytoscape elements: [{'data': {...}}, ...]
    """
    elements = []
    
    # Create owner nodes
    if filters.get('show_owners', True):
        for owner in data['owners'].iter_rows(named=True):
            if filter_matches(owner, filters):
                elements.append({
                    'data': {
                        'id': f"owner_{owner['ID #']}",
                        'label': owner['Employee Last Name'],
                        'type': 'owner',
                        'full_data': owner
                    },
                    'classes': 'owner'
                })
    
    # Create skill nodes
    if filters.get('show_skills', True):
        for skill in get_all_skills(data['owner_skills'], data['project_skills']):
            elements.append({
                'data': {
                    'id': f"skill_{skill}",
                    'label': skill,
                    'type': 'skill'
                },
                'classes': 'skill'
            })
    
    # Create project nodes
    if filters.get('show_projects', True):
        for idx, project in enumerate(data['projects'].iter_rows(named=True)):
            if filter_matches(project, filters):
                elements.append({
                    'data': {
                        'id': f"project_{idx}",
                        'label': project['Title'],
                        'type': 'project',
                        'full_data': project
                    },
                    'classes': 'project'
                })
    
    # Create edges: owner → skill
    for row in data['owner_skills'].iter_rows(named=True):
        owner_id = f"owner_{row['employee_id']}"
        for skill in get_all_skills(data['owner_skills'], data['project_skills']):
            rating = row.get(skill)
            if rating is not None and not (isinstance(rating, float) and pl.Float64.is_nan(rating)) and rating >= filters.get('min_rating', 0):
                elements.append({
                    'data': {
                        'source': owner_id,
                        'target': f"skill_{skill}",
                        'weight': rating,
                        'type': 'owner_skill'
                    }
                })
    
    # Create edges: project → skill
    for idx, row in enumerate(data['project_skills'].iter_rows(named=True)):
        project_id = f"project_{idx}"
        for skill in get_all_skills(data['owner_skills'], data['project_skills']):
            rating = row.get(skill)
            if rating is not None and not (isinstance(rating, float) and pl.Float64.is_nan(rating)) and rating >= filters.get('min_rating', 0):
                elements.append({
                    'data': {
                        'source': project_id,
                        'target': f"skill_{skill}",
                        'weight': rating,
                        'type': 'project_skill'
                    }
                })
    
    return elements
```

### Step 3: Create UI Components

5. Create `components/header.py`:
   - App title and description
   - Quick stats (# owners, # projects, # skills)

6. Create `components/filters.py`:
   - Skill rating slider (0-5)
   - Service area dropdown
   - Search input
   - Node type checkboxes (show/hide owners/projects/skills)
   - Reset button

7. Create `components/network.py`:
   - Cytoscape component with proper styling
   - Layout configuration (cola or cose)
   - Node styling (shape, color by type)
   - Edge styling

8. Create `components/sidebar.py`:
   - Collapsible detail panel
   - Dynamic content based on selected node type
   - Show related entities (e.g., if owner selected, show their projects)

### Step 4: Build Main Application

9. Create `app.py`:
   - Initialize Dash app with Bootstrap theme
   - Define layout combining all components
   - Implement callbacks:
     - `update_network`: Filters → Network graph
     - `update_sidebar`: Clicked node → Detail panel
     - `reset_filters`: Reset button → Clear all filters

```python
# app.py structure
import dash
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import dash_cytoscape as cyto

from data.loader import load_data
from utils.graph_builder import build_network_elements
from components import header, filters, network, sidebar

# Load data once at startup
DATA = load_data('data/larger_sample_main.xlsx')

# Initialize app
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True
)

# Define layout
app.layout = dbc.Container([
    header.create(),
    
    dbc.Row([
        # Left: Filters
        dbc.Col([
            filters.create()
        ], width=2),
        
        # Center: Network or Table view
        dbc.Col([
            dcc.Tabs(id='view-tabs', value='network', children=[
                dcc.Tab(label='Network View', value='network'),
                dcc.Tab(label='Table View', value='table')
            ]),
            html.Div(id='main-view')
        ], width=7),
        
        # Right: Detail sidebar
        dbc.Col([
            sidebar.create()
        ], width=3)
    ])
], fluid=True)

# Callback: Update network based on filters
@app.callback(
    Output('network-graph', 'elements'),
    [Input('skill-rating-slider', 'value'),
     Input('service-area-dropdown', 'value'),
     Input('search-input', 'value'),
     Input('show-owners-check', 'value'),
     Input('show-projects-check', 'value'),
     Input('show-skills-check', 'value')]
)
def update_network(min_rating, service_area, search, show_owners, show_projects, show_skills):
    filters = {
        'min_rating': min_rating,
        'service_area': service_area,
        'search': search,
        'show_owners': show_owners,
        'show_projects': show_projects,
        'show_skills': show_skills
    }
    return build_network_elements(DATA, filters)

# Callback: Update sidebar when node clicked
@app.callback(
    Output('detail-panel', 'children'),
    Input('network-graph', 'tapNodeData')
)
def update_sidebar(node_data):
    if node_data is None:
        return html.Div("Click a node to see details")
    
    node_type = node_data.get('type')
    node_id = node_data.get('id')
    
    if node_type == 'owner':
        return sidebar.create_owner_details(node_data, DATA)
    elif node_type == 'project':
        return sidebar.create_project_details(node_data, DATA)
    elif node_type == 'skill':
        return sidebar.create_skill_details(node_data, DATA)

# Callback: Switch between network and table view
@app.callback(
    Output('main-view', 'children'),
    Input('view-tabs', 'value')
)
def render_view(tab):
    if tab == 'network':
        return network.create()
    elif tab == 'table':
        return create_table_view(DATA)

if __name__ == '__main__':
    app.run_server(debug=True, host='0.0.0.0', port=8050)
```

### Step 5: Styling and Polish

10. Create `assets/custom.css`:
    - Network node styling (colors, shapes, sizes)
    - Sidebar styling
    - Filter panel styling
    - Responsive layout adjustments

```css
/* assets/custom.css structure */

/* Network graph container */
#network-graph {
    border: 1px solid #ddd;
    border-radius: 5px;
    background-color: #fafafa;
}

/* Node styling via Cytoscape stylesheet */
.owner {
    background-color: #4A90E2;
    shape: ellipse;
}

.project {
    background-color: #7ED321;
    shape: rectangle;
}

.skill {
    background-color: #F5A623;
    shape: triangle;
}

/* Sidebar */
#detail-panel {
    background-color: #f8f9fa;
    padding: 20px;
    border-radius: 5px;
    max-height: 600px;
    overflow-y: auto;
}

/* Filter panel */
.filter-section {
    background-color: white;
    padding: 15px;
    border-radius: 5px;
    margin-bottom: 10px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}
```

### Step 6: Cytoscape Graph Configuration

Important Cytoscape settings for optimal network visualization:

```python
# In components/network.py

cyto.Cytoscape(
    id='network-graph',
    elements=[],  # Populated by callback
    style={'width': '100%', 'height': '600px'},
    layout={
        'name': 'cose',  # Physics-based layout
        'animate': True,
        'nodeRepulsion': 8000,
        'idealEdgeLength': 100,
        'edgeElasticity': 100,
        'nestingFactor': 1.2,
        'gravity': 1,
        'numIter': 1000,
        'randomize': False
    },
    stylesheet=[
        # Node styling
        {
            'selector': '.owner',
            'style': {
                'background-color': '#4A90E2',
                'label': 'data(label)',
                'shape': 'ellipse',
                'width': 60,
                'height': 60,
                'font-size': '10px',
                'text-valign': 'center',
                'text-halign': 'center',
                'color': '#000',
                'text-outline-width': 2,
                'text-outline-color': '#fff'
            }
        },
        {
            'selector': '.project',
            'style': {
                'background-color': '#7ED321',
                'label': 'data(label)',
                'shape': 'rectangle',
                'width': 70,
                'height': 50,
                'font-size': '9px',
                'text-valign': 'center',
                'text-halign': 'center',
                'color': '#000',
                'text-outline-width': 2,
                'text-outline-color': '#fff'
            }
        },
        {
            'selector': '.skill',
            'style': {
                'background-color': '#F5A623',
                'label': 'data(label)',
                'shape': 'triangle',
                'width': 50,
                'height': 50,
                'font-size': '8px',
                'text-valign': 'center',
                'text-halign': 'center',
                'color': '#000',
                'text-outline-width': 2,
                'text-outline-color': '#fff'
            }
        },
        # Edge styling
        {
            'selector': 'edge',
            'style': {
                'width': 2,
                'line-color': '#ccc',
                'target-arrow-color': '#ccc',
                'curve-style': 'bezier',
                'opacity': 0.5
            }
        },
        # Highlighted nodes
        {
            'selector': ':selected',
            'style': {
                'border-width': 3,
                'border-color': '#000',
                'background-color': '#FFD700'
            }
        }
    ]
)
```

## Testing and Validation

### Test Cases
1. **Load data**: Verify all 25 owners, 20 projects, 39 skills load correctly
2. **Network rendering**: All nodes and edges display
3. **Click interaction**: Clicking node updates sidebar
4. **Filtering**: 
   - Skill rating slider filters edges correctly
   - Service area dropdown filters owners/projects
   - Search finds matching nodes
5. **Performance**: Network renders smoothly with full dataset
6. **Table view**: Data displays correctly in tabular format

### Expected Behavior
- **Initial load**: Full network with ~84 nodes (25 owners + 20 projects + 39 skills)
- **Click owner**: Sidebar shows name, title, skills with ratings, related projects
- **Click project**: Sidebar shows project details, required skills, team members
- **Click skill**: Sidebar shows owners who have it, projects that need it
- **Filter by skill rating ≥3**: Removes low-rated skill edges, orphaned skill nodes
- **Search "Python"**: Highlights Python skill node and connected nodes

## Deployment Notes (For Work Computer - NOT in this project)

When the user moves this to their work computer, they will need to:

1. **Data connection**: Replace file loading with SharePoint connection
   ```python
   # Instead of: pl.read_excel('data/larger_sample_main.xlsx')
   # Use: pl.read_excel('https://technomics.sharepoint.com/.../data.xlsx')
   # Or: SharePoint REST API, Microsoft Graph API
   # Note: Polars can read directly from URLs or you may need to download first
   ```

2. **Authentication**: Add Microsoft SSO
   ```python
   # Use dash-auth or custom OAuth flow
   # Integrate with Azure AD
   ```

3. **Deployment**: Configure for Shiny Server or standalone server
   ```bash
   # Option A: Run as standalone app
   gunicorn app:server -b 0.0.0.0:8050
   
   # Option B: Configure for Shiny Server (if it supports WSGI)
   # May need to adapt for Shiny Server's expectations
   ```

4. **Package whitelisting**: Submit requirements.txt to IT for approval

## Success Criteria

This prototype is successful if:
- ✅ Network visualization displays all nodes and edges
- ✅ Clicking any node updates the detail sidebar correctly
- ✅ Filters work smoothly (skill rating, service area, search)
- ✅ Performance is responsive (<2 second load, <0.5 second interactions)
- ✅ Code is clean, well-organized, and commented
- ✅ Easy to transfer to work computer (portable, well-documented)
- ✅ Demonstrates value proposition vs. Microsoft Lists

## Key Principles

1. **Portability First**: Code should be easy to move to work computer
2. **Sample Data Only**: No authentication, no external connections
3. **Production Quality**: Write clean code as if deploying to production
4. **Documentation**: Comment complex logic, especially graph building
5. **Modularity**: Separate concerns (data, UI, logic) for easier modification
6. **Performance-Oriented**: Use Polars for fast data operations, especially important when scaling to full dataset

### Important Polars Notes
- **Iteration**: Use `df.iter_rows(named=True)` instead of pandas' `iterrows()`
- **Null handling**: Use `is not None` and explicit null checks instead of `pd.notna()`
- **Column access**: Use `.columns` (same as pandas) but return types may differ
- **Converting to dict**: Rows from `iter_rows(named=True)` are already dicts
- **Excel reading**: Polars can read Excel files directly with `pl.read_excel()`

## Getting Started

```bash
# Create project directory
mkdir scope
cd scope

# Create subdirectories
mkdir -p data components utils assets

# Copy larger_sample_main.xlsx to data/ folder
cp /path/to/larger_sample_main.xlsx data/

# Create requirements.txt
cat > requirements.txt << EOF
dash>=2.14.0
dash-cytoscape>=1.0.0
dash-bootstrap-components>=1.5.0
polars>=1.20.0
openpyxl>=3.1.0
plotly>=5.18.0
EOF

# Install dependencies
pip install -r requirements.txt

# Start building!
# Begin with data/loader.py, then utils/graph_builder.py, then app.py
```

## Questions to Ask During Development

If you encounter ambiguity:
1. **Data edge cases**: How to handle owners with no skills? Projects with no skill requirements?
2. **Network density**: If network is too crowded, should we implement clustering or pagination?
3. **Skill taxonomy**: Should we attempt to merge similar skills (e.g., "R" and "r")?
4. **Performance**: If network is slow, should we implement lazy loading or pagination?

**For now, implement the straightforward version. User will refine later.**

## Final Notes

This is a sophisticated application that will demonstrate clear value over basic filtering tools. The network visualization is the "killer feature" that justifies the development effort. Focus on making the graph interaction smooth and intuitive - that's what will impress stakeholders.

Good luck! Build something great. 🚀

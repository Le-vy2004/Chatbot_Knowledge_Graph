"""
Knowledge Graph Visualization Module
Visualizes the Vietnamese History Knowledge Graph using Streamlit and PyVis
"""

import streamlit as st
import sys
from pathlib import Path
import json
from pyvis.network import Network
import tempfile
import os

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core import KGBuilder, setup_logger

logger = setup_logger(__name__)

def create_network_visualization(kg_builder, height="600px", width="100%"):
    """Create interactive network visualization of the KG"""

    # Create PyVis network
    net = Network(height=height, width=width, bgcolor="#ffffff", font_color="#000000")

    # Get graph data
    graph = kg_builder.get_graph()

    # Define colors for different node types
    node_colors = {
        "Dynasty": "#FF6B6B",
        "Hero": "#4ECDC4",
        "Battle": "#45B7D1",
        "General": "#FFA07A",
        "Person": "#98D8C8"
    }

    # Add nodes
    nodes_added = set()
    for subject, predicate, obj in graph:
        # Add subject node
        subject_str = str(subject).replace("http://example.org/vn_history/", "")
        if subject_str not in nodes_added:
            # Determine node type
            node_type = "Person"  # default
            for s, p, o in graph.triples((subject, None, None)):
                if str(p) == "http://www.w3.org/1999/02/22-rdf-syntax-ns#type":
                    type_uri = str(o).replace("http://example.org/vn_history/", "")
                    if type_uri in node_colors:
                        node_type = type_uri
                        break

            # Get name if available
            name = subject_str
            for s, p, o in graph.triples((subject, None, None)):
                if str(p) == "http://example.org/vn_history/name":
                    name = str(o)
                    break

            net.add_node(subject_str, label=name, color=node_colors.get(node_type, "#98D8C8"),
                        title=f"{node_type}: {name}")
            nodes_added.add(subject_str)

        # Add object node if it's a URI
        if isinstance(obj, str) and obj.startswith("http://example.org/vn_history/"):
            obj_str = obj.replace("http://example.org/vn_history/", "")
            if obj_str not in nodes_added:
                # Get object name
                obj_name = obj_str
                obj_type = "Person"
                for s, p, o in graph.triples((obj, None, None)):
                    if str(p) == "http://example.org/vn_history/name":
                        obj_name = str(o)
                    elif str(p) == "http://www.w3.org/1999/02/22-rdf-syntax-ns#type":
                        type_uri = str(o).replace("http://example.org/vn_history/", "")
                        if type_uri in node_colors:
                            obj_type = type_uri

                net.add_node(obj_str, label=obj_name, color=node_colors.get(obj_type, "#98D8C8"),
                            title=f"{obj_type}: {obj_name}")
                nodes_added.add(obj_str)

    # Add edges
    for subject, predicate, obj in graph:
        subject_str = str(subject).replace("http://example.org/vn_history/", "")
        pred_str = str(predicate).replace("http://example.org/vn_history/", "")

        if isinstance(obj, str) and obj.startswith("http://example.org/vn_history/"):
            obj_str = obj.replace("http://example.org/vn_history/", "")
            net.add_edge(subject_str, obj_str, title=pred_str, label=pred_str)
        elif not str(obj).startswith("http://"):  # Literal values
            # For literals, create a value node
            value_node = f"{subject_str}_{pred_str}"
            net.add_node(value_node, label=str(obj), color="#F7DC6F",
                        title=f"{pred_str}: {str(obj)}", shape="box")
            net.add_edge(subject_str, value_node, title=pred_str, label=pred_str)

    # Configure physics
    net.set_options("""
    {
      "physics": {
        "barnesHut": {
          "gravitationalConstant": -8000,
          "centralGravity": 0.3,
          "springLength": 95,
          "springConstant": 0.04,
          "damping": 0.09
        },
        "minVelocity": 0.75
      }
    }
    """)

    return net

def main():
    st.set_page_config(
        page_title="Knowledge Graph Visualization",
        page_icon="🕸️",
        layout="wide"
    )

    st.markdown("# 🕸️ Knowledge Graph Visualization")
    st.markdown("### Interactive visualization of Vietnamese History Knowledge Graph")

    # Initialize KG
    with st.spinner("Loading Knowledge Graph..."):
        kg_builder = KGBuilder(load_from_file=True)

    # Create tabs
    tab1, tab2 = st.tabs(["📊 Network View", "📋 Graph Statistics"])

    with tab1:
        st.markdown("### Interactive Knowledge Graph")

        # Create visualization
        net = create_network_visualization(kg_builder)

        # Save to temporary HTML file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            net.save_graph(f.name)
            html_file = f.name

        # Read and display HTML
        with open(html_file, 'r', encoding='utf-8') as f:
            html_content = f.read()

        st.components.v1.html(html_content, height=600)

        # Cleanup
        os.unlink(html_file)

    with tab2:
        st.markdown("### Graph Statistics")

        graph = kg_builder.get_graph()

        # Count triples
        total_triples = len(graph)

        # Count nodes by type
        node_types = {}
        for s, p, o in graph:
            if str(p) == "http://www.w3.org/1999/02/22-rdf-syntax-ns#type":
                type_name = str(o).replace("http://example.org/vn_history/", "")
                node_types[type_name] = node_types.get(type_name, 0) + 1

        # Count unique nodes
        subjects = set()
        objects = set()
        for s, p, o in graph:
            subjects.add(str(s))
            if isinstance(o, str) and o.startswith("http://example.org/vn_history/"):
                objects.add(o)

        unique_nodes = len(subjects.union(objects))

        # Display stats
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Triples", total_triples)

        with col2:
            st.metric("Unique Nodes", unique_nodes)

        with col3:
            st.metric("Node Types", len(node_types))

        st.markdown("#### Node Types Distribution")
        for node_type, count in node_types.items():
            st.write(f"- **{node_type}**: {count} nodes")

        st.markdown("#### Sample Triples")
        st.code("""
Example triples in the graph:
- Dynasty → foundedBy → Person
- Hero → participatedIn → Battle
- Battle → ledBy → Person
- General → title → String
- Person → brother_of → Person
        """)

if __name__ == "__main__":
    main()
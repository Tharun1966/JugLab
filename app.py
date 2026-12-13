
import streamlit as st
import matplotlib.pyplot as plt
import textwrap

from solver import solve_water_jug


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="JugLab | AI Search Laboratory",
    page_icon="💧",
    layout="wide"
)


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #e5e7eb;
}

section[data-testid="stSidebar"] {
    background: #111827;
}

h1, h2, h3 {
    color: #f8fafc;
}

div[data-testid="stMetric"] {
    background: #151f32;
    border: 1px solid #25334a;
    border-radius: 12px;
    padding: 16px;
}

.stButton button {
    background: #06b6d4;
    color: #07111f;
    border-radius: 9px;
    font-weight: bold;
    min-height: 42px;
    border: none;
}

.stButton button:hover {
    background: #22d3ee;
    color: #07111f;
}

.jug-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    padding: 18px;
    background: #111827;
    border: 1px solid #26364d;
    border-radius: 16px;
}

.jug {
    position: relative;
    width: 115px;
    height: 230px;
    border: 3px solid #94a3b8;
    border-top: 5px solid #cbd5e1;
    border-radius: 8px 8px 24px 24px;
    overflow: hidden;
    background: rgba(255,255,255,0.025);
}

.water {
    position: absolute;
    bottom: 0;
    left: 0;
    width: 100%;
    background: linear-gradient(
        180deg,
        #22d3ee,
        #0284c7
    );
    transition: height 0.8s ease-in-out;
    border-radius: 3px 3px 17px 17px;
}

.water::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 7px;
    background: rgba(255,255,255,0.35);
    border-radius: 50%;
}

.jug-name {
    color: #e2e8f0;
    font-weight: bold;
    font-size: 18px;
}

.jug-value {
    color: #22d3ee;
    font-size: 22px;
    font-weight: bold;
}

.jug-capacity {
    color: #94a3b8;
    font-size: 12px;
}

.operation-card {
    background: #14263a;
    border: 1px solid #155e75;
    border-radius: 12px;
    padding: 16px;
    margin: 12px 0;
}

.operation-title {
    color: #22d3ee;
    font-size: 13px;
    font-weight: bold;
}

.operation-text {
    color: #f8fafc;
    font-size: 19px;
    font-weight: bold;
    margin-top: 5px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.title("💧 JugLab")

st.markdown(
    "### Intelligent Water Jug Solver"
)

st.caption(
    "CLASSICAL AI  /  STATE-SPACE SEARCH  /  "
    "BFS & DFS EXPERIMENT LAB"
)

st.divider()


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("⚙️ Puzzle Configuration")

capacity_a = st.sidebar.number_input(
    "Jug A Capacity (Litres)",
    min_value=1,
    max_value=100,
    value=4
)

capacity_b = st.sidebar.number_input(
    "Jug B Capacity (Litres)",
    min_value=1,
    max_value=100,
    value=3
)

target = st.sidebar.number_input(
    "Target Quantity (Litres)",
    min_value=0,
    max_value=100,
    value=2
)

st.sidebar.divider()

st.sidebar.markdown("### Search algorithms")

st.sidebar.info(
    "**BFS:** Searches level by level and "
    "guarantees a shortest path.\n\n"
    "**DFS:** Explores one path deeply before "
    "backtracking."
)

st.sidebar.caption(
    "JugLab Advanced Edition"
)


# ==========================================
# VISUALIZATION FUNCTION
# ==========================================

_JUG_HTML = """
<div class="jug-wrapper">
    <div class="jug-name" id="jug-name"></div>
    <div class="jug">
        <div class="water" id="jug-water"></div>
    </div>
    <div class="jug-value" id="jug-value"></div>
    <div class="jug-capacity" id="jug-capacity"></div>
</div>
"""

_JUG_CSS = """
.jug-wrapper {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 12px;
    padding: 18px;
    background: #111827;
    border: 1px solid #26364d;
    border-radius: 16px;
    font-family: inherit;
}

.jug {
    position: relative;
    width: 115px;
    height: 230px;
    border: 3px solid #94a3b8;
    border-top: 5px solid #cbd5e1;
    border-radius: 8px 8px 24px 24px;
    overflow: hidden;
    background: rgba(255, 255, 255, 0.025);
}

.water {
    position: absolute;
    bottom: 0;
    left: 0;
    width: 100%;
    height: 0%;
    opacity: 0;
    background: linear-gradient(180deg, #22d3ee, #0284c7);
    transition: height 0.75s cubic-bezier(0.4, 0, 0.2, 1), opacity 0.25s ease;
    border-radius: 3px 3px 17px 17px;
}

.water::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 7px;
    background: rgba(255, 255, 255, 0.35);
    border-radius: 50%;
}

.jug-name {
    color: #e2e8f0;
    font-weight: bold;
    font-size: 18px;
}

.jug-value {
    color: #22d3ee;
    font-size: 22px;
    font-weight: bold;
}

.jug-capacity {
    color: #94a3b8;
    font-size: 12px;
}
"""

_JUG_JS = """
export default function (component) {
    const { data, parentElement } = component;
    if (!data) return;

    const nameEl = parentElement.querySelector("#jug-name");
    const waterEl = parentElement.querySelector("#jug-water");
    const valueEl = parentElement.querySelector("#jug-value");
    const capEl = parentElement.querySelector("#jug-capacity");
    if (!nameEl || !waterEl || !valueEl || !capEl) return;

    nameEl.textContent = data.name ?? "";
    valueEl.textContent = `${data.amount} L`;
    capEl.textContent = `Capacity: ${data.capacity} L`;

    const pct =
        data.capacity > 0
            ? Math.max(0, Math.min(100, (data.amount / data.capacity) * 100))
            : 0;

    requestAnimationFrame(() => {
        waterEl.style.height = `${pct}%`;
        waterEl.style.opacity = data.amount > 0 ? "1" : "0";
    });
}
"""


@st.cache_resource
def _get_jug_component():
    return st.components.v2.component(
        "jug_visualizer",
        html=_JUG_HTML,
        css=_JUG_CSS,
        js=_JUG_JS,
    )


def render_jug(name, amount, capacity):
    """Render an animated water jug whose water level transitions smoothly."""
    jug_component = _get_jug_component()
    jug_component(
        key=f"jug_{name}",
        data={
            "name": str(name),
            "amount": int(amount),
            "capacity": int(capacity),
        },
    )


# ==========================================
# SEARCH TREE VISUALIZATION
# ==========================================

_NODE_STYLE_MAP = {
    "target": {
        "label": "Target Reached",
        "color": "#10b981",
        "borderColor": "#6ee7b7",
        "borderWidth": 3,
    },
    "explored": {
        "label": "Explored State",
        "color": "#0284c7",
        "borderColor": "#38bdf8",
        "borderWidth": 2,
    },
    "discovered": {
        "label": "Discovered (Not Yet Explored)",
        "color": "#475569",
        "borderColor": "#94a3b8",
        "borderWidth": 2,
    },
}


def _compute_tree_positions(children, root=(0, 0)):
    """Compute non-overlapping (x, y) coordinates for a search tree."""
    positions = {}
    next_leaf_x = 0

    def dfs_layout(node, depth):
        nonlocal next_leaf_x
        node_children = children.get(node, [])
        if not node_children:
            x = float(next_leaf_x)
            next_leaf_x += 1
        else:
            xs = [dfs_layout(child, depth + 1) for child in node_children]
            x = (xs[0] + xs[-1]) / 2.0
        positions[node] = (x * 125.0, depth * 105.0)
        return x

    dfs_layout(root, 0)
    return positions


def _build_search_tree_option(
    search_tree,
    *,
    exploration_cutoff=None,
    highlight_solution=True,
):
    """Build an Apache ECharts graph option and visible node metadata."""
    positions = _compute_tree_positions(search_tree["children"])
    nodes = search_tree["nodes"]
    edges = search_tree["edges"]
    max_explore = len(search_tree["explored_order"])

    visible_nodes = []
    visible_states = {}
    echarts_nodes = []
    counts = {"target": 0, "explored": 0, "discovered": 0}

    for node in nodes:
        if exploration_cutoff is not None and node["discovered_at"] > exploration_cutoff:
            continue

        if exploration_cutoff is None:
            status = node["status"]
        else:
            exp_step = node["explored_step"]
            if exp_step is not None and exp_step <= exploration_cutoff + 1:
                if (
                    node["status"] == "target"
                    and exploration_cutoff >= max_explore - 1
                ):
                    status = "target"
                else:
                    status = "explored"
            else:
                status = "discovered"

        counts[status] += 1
        state = node["state"]
        a, b = state
        x, y = positions[state]
        style = _NODE_STYLE_MAP[status]

        item_style = {
            "color": style["color"],
            "borderColor": style["borderColor"],
            "borderWidth": style["borderWidth"],
            "borderRadius": 10,
        }
        if highlight_solution and node["on_solution_path"] and status != "discovered":
            item_style["shadowBlur"] = 14
            item_style["shadowColor"] = "#22d3ee"

        exp_text = (
            f"Explored #{node['explored_step']}"
            if status != "discovered" and node["explored_step"] is not None
            else "In Frontier (Unexplored)"
        )
        route_text = " | On Solution Path" if node["on_solution_path"] else ""

        visible_nodes.append({**node, "display_status": status})
        visible_states[state] = status
        echarts_nodes.append({
            "name": f"({a}, {b})",
            "value": (
                f"Jug A: {a} L, Jug B: {b} L | {style['label']} | "
                f"{exp_text} | Via: {node['action']}{route_text}"
            ),
            "x": x,
            "y": y,
            "itemStyle": item_style,
            "label": {
                "show": True,
                "position": "inside",
                "color": "#f8fafc",
                "fontWeight": "bold",
                "fontSize": 12,
                "formatter": "{b}",
            },
        })

    echarts_links = []
    for edge in edges:
        src = edge["source"]
        dst = edge["target"]
        if src not in visible_states or dst not in visible_states:
            continue

        is_solution_link = (
            highlight_solution
            and edge["on_solution_path"]
            and visible_states[dst] != "discovered"
        )
        echarts_links.append({
            "source": f"({src[0]}, {src[1]})",
            "target": f"({dst[0]}, {dst[1]})",
            "value": f"{edge['action']}: ({src[0]}, {src[1]}) → ({dst[0]}, {dst[1]})",
            "lineStyle": {
                "color": "#22d3ee" if is_solution_link else "#64748b",
                "width": 3.5 if is_solution_link else 1.6,
                "opacity": 1.0 if is_solution_link else 0.72,
                "curveness": 0.08,
            },
        })

    option = {
        "tooltip": {
            "trigger": "item",
            "formatter": "{b}<br/>{c}",
        },
        "series": [
            {
                "type": "graph",
                "layout": "none",
                "roam": True,
                "selectedMode": "single",
                "symbol": "roundRect",
                "symbolSize": [76, 38],
                "edgeSymbol": ["none", "arrow"],
                "edgeSymbolSize": [4, 10],
                "data": echarts_nodes,
                "links": echarts_links,
                "emphasis": {
                    "focus": "adjacency",
                    "lineStyle": {"width": 4},
                },
                "select": {
                    "itemStyle": {
                        "borderColor": "#facc15",
                        "borderWidth": 3,
                    }
                },
            }
        ],
    }

    return option, visible_nodes, counts


def _render_search_tree_section(result, cap_a, cap_b):
    """Render the interactive AI search tree and selected-node inspector."""
    search_tree = result.get("search_tree")
    if not search_tree:
        return

    st.subheader("🌳 Interactive AI Search Tree")
    st.caption(
        "Search Tree = all states discovered by the algorithm while thinking. "
        "Solution Path = the winning route from (0, 0) to the green target node."
    )

    st.html(
        """
        <div style="display:flex; flex-wrap:wrap; gap:14px; align-items:center; margin:4px 0 12px 0; font-size:13px;">
            <span style="display:inline-flex; align-items:center; gap:6px;">
                <span style="width:14px; height:14px; border-radius:4px; background:#10b981; border:2px solid #6ee7b7; display:inline-block;"></span>
                Target reached
            </span>
            <span style="display:inline-flex; align-items:center; gap:6px;">
                <span style="width:14px; height:14px; border-radius:4px; background:#0284c7; border:2px solid #38bdf8; display:inline-block;"></span>
                Explored state
            </span>
            <span style="display:inline-flex; align-items:center; gap:6px;">
                <span style="width:14px; height:14px; border-radius:4px; background:#475569; border:2px solid #94a3b8; display:inline-block;"></span>
                Discovered, not yet explored
            </span>
            <span style="display:inline-flex; align-items:center; gap:6px;">
                <span style="width:20px; height:3px; background:#22d3ee; display:inline-block;"></span>
                Final solution path
            </span>
        </div>
        """
    )

    ctrl_left, ctrl_right = st.columns([2, 1], vertical_alignment="bottom")
    with ctrl_left:
        tree_mode = st.segmented_control(
            "Tree view mode",
            ["Final Search Tree", "Step-by-Step Search Replay"],
            default="Final Search Tree",
            key="search_tree_mode",
        )
    with ctrl_right:
        highlight_solution = st.toggle(
            "Highlight final solution path",
            value=True,
            key="highlight_solution_path",
        )

    explored_order = search_tree["explored_order"]
    max_explore = len(explored_order) - 1
    exploration_cutoff = None

    if tree_mode == "Step-by-Step Search Replay" and max_explore > 0:
        st.session_state.setdefault("search_tree_replay_step", max_explore)
        if st.session_state["search_tree_replay_step"] > max_explore:
            st.session_state["search_tree_replay_step"] = max_explore
        exploration_cutoff = st.slider(
            "Algorithm exploration step (watch nodes move from grey to blue to green)",
            min_value=0,
            max_value=max_explore,
            key="search_tree_replay_step",
        )
        popped_state = explored_order[exploration_cutoff]
        st.caption(
            f"Exploration #{exploration_cutoff + 1} of {len(explored_order)}: "
            f"expanding state {popped_state}"
        )

    option, visible_nodes, counts = _build_search_tree_option(
        search_tree,
        exploration_cutoff=exploration_cutoff,
        highlight_solution=highlight_solution,
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Discovered in Tree", len(visible_nodes))
    m2.metric("Explored (Blue)", counts["explored"])
    m3.metric("Frontier / Unexplored (Grey)", counts["discovered"])
    m4.metric("Solution Path Steps", result["steps"])

    event = st.echarts_chart(
        option,
        height=460,
        on_select="rerun",
        key="search_tree_chart",
        alt=(
            f"{result['algorithm']} search tree with {len(visible_nodes)} discovered "
            f"states and {result['steps']} steps on the solution path"
        ),
    )

    selected_node = None
    if event and event.selection and event.selection.selected:
        for sel in event.selection.selected:
            if sel.get("data_type") == "node" and sel.get("data_indices"):
                idx = sel["data_indices"][0]
                if 0 <= idx < len(visible_nodes):
                    selected_node = visible_nodes[idx]
                    break

    if selected_node is not None:
        sel_a, sel_b = selected_node["state"]
        status_label = _NODE_STYLE_MAP[selected_node["display_status"]]["label"]
        parent_text = (
            str(selected_node["parent"])
            if selected_node["parent"] is not None
            else "Root"
        )
        role_text = (
            "Part of the Final Solution Path"
            if selected_node["on_solution_path"]
            else "Search Tree Branch (not on final solution path)"
        )
        with st.container(border=True):
            st.markdown(f"**Selected State: `({sel_a}, {sel_b})`** — {status_label}")
            s1, s2, s3, s4 = st.columns(4)
            s1.metric("Jug A", f"{sel_a} / {cap_a} L")
            s2.metric("Jug B", f"{sel_b} / {cap_b} L")
            s3.metric("Tree Depth", selected_node["depth"])
            s4.metric(
                "Explored Order",
                f"#{selected_node['explored_step']}"
                if selected_node["explored_step"] is not None
                else "Unexplored",
            )
            st.caption(
                f"Transition: {selected_node['action']} (from {parent_text}) • {role_text}"
            )
    else:
        st.caption(
            "Tip: Drag to pan, scroll to zoom, hover for transition details, or click any node to inspect its state."
        )


# ==========================================
# METRIC COMPARISON CHART
# ==========================================

def comparison_chart(title, bfs_value, dfs_value, unit=""):

    fig, ax = plt.subplots(figsize=(6, 3.2))

    bars = ax.bar(
        ["BFS", "DFS"],
        [bfs_value, dfs_value],
        color=["#06b6d4", "#818cf8"],
        width=0.5
    )

    ax.set_title(title, color="white", pad=15)
    ax.set_ylabel(unit, color="white")

    ax.set_facecolor("#111827")
    fig.patch.set_facecolor("#111827")

    ax.tick_params(colors="white")

    ax.spines["bottom"].set_color("#64748b")
    ax.spines["left"].set_color("#64748b")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    for bar in bars:
        height = bar.get_height()

        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            f"{height:.3f}" if isinstance(height, float)
            else str(height),
            ha="center",
            va="bottom",
            color="white"
        )

    st.pyplot(fig)
    plt.close(fig)


# ==========================================
# TABS
# ==========================================

solve_tab, compare_tab, about_tab = st.tabs([
    "🧪 Interactive Solver",
    "📊 BFS vs DFS Laboratory",
    "🧠 AI Concepts"
])


# ==========================================
# TAB 1: INTERACTIVE SOLVER
# ==========================================

with solve_tab:

    st.subheader("Solve your water jug puzzle")

    st.write(
        "Choose a search algorithm and explore "
        "the solution one state at a time."
    )

    algorithm = st.radio(
        "Search Algorithm",
        ["BFS", "DFS"],
        horizontal=True,
        key="single_algorithm"
    )

    if st.button(
        "🚀 Solve Puzzle",
        key="solve_button",
        width="stretch"
    ):

        result = solve_water_jug(
            int(capacity_a),
            int(capacity_b),
            int(target),
            algorithm
        )

        st.session_state["single_result"] = result
        st.session_state["single_config"] = (
            int(capacity_a),
            int(capacity_b),
            int(target)
        )

        st.session_state["step_slider"] = 0
        st.session_state["is_playing"] = False
        st.session_state["just_toggled_play"] = False

    if "single_result" in st.session_state:

        result = st.session_state["single_result"]

        saved_a, saved_b, saved_target = (
            st.session_state["single_config"]
        )

        if result["solved"]:

            st.success("🎯 Target quantity reached!")

            # Performance metrics

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Algorithm",
                result["algorithm"]
            )

            c2.metric(
                "Solution Steps",
                result["steps"]
            )

            c3.metric(
                "Explored States",
                result["explored_states"]
            )

            c4.metric(
                "Execution Time",
                f"{result['execution_time'] * 1000:.3f} ms"
            )

            st.divider()

            st.subheader("💧 Animated Jug Visualization")

            path = result["path"]
            max_step = len(path) - 1

            st.session_state.setdefault("step_slider", 0)
            st.session_state.setdefault("is_playing", False)

            if st.session_state["step_slider"] > max_step:
                st.session_state["step_slider"] = max_step

            def _pause_animation():
                st.session_state["is_playing"] = False

            def _step_prev():
                st.session_state["is_playing"] = False
                st.session_state["step_slider"] = max(
                    0, st.session_state["step_slider"] - 1
                )

            def _step_next():
                st.session_state["is_playing"] = False
                st.session_state["step_slider"] = min(
                    max_step, st.session_state["step_slider"] + 1
                )

            def _reset_steps():
                st.session_state["is_playing"] = False
                st.session_state["step_slider"] = 0

            @st.fragment(
                run_every=0.9 if st.session_state.get("is_playing", False) else None
            )
            def render_animated_solution():
                if st.session_state.get("is_playing", False):
                    if st.session_state.pop("just_toggled_play", False):
                        pass
                    elif st.session_state["step_slider"] < max_step:
                        st.session_state["step_slider"] += 1
                    else:
                        st.session_state["is_playing"] = False
                        st.rerun()

                c_play, c_prev, c_next, c_reset = st.columns(4)

                with c_play:
                    if st.session_state.get("is_playing", False):
                        if st.button(
                            "Pause",
                            icon=":material/pause:",
                            key="pause_anim",
                            width="stretch",
                            on_click=_pause_animation,
                        ):
                            st.rerun()
                    else:
                        if st.button(
                            "Play",
                            icon=":material/play_arrow:",
                            key="play_anim",
                            width="stretch",
                            disabled=max_step == 0,
                        ):
                            if st.session_state["step_slider"] >= max_step:
                                st.session_state["step_slider"] = 0
                            elif st.session_state["step_slider"] < max_step:
                                st.session_state["step_slider"] += 1
                            st.session_state["is_playing"] = True
                            st.session_state["just_toggled_play"] = True
                            st.rerun()

                with c_prev:
                    if st.button(
                        "Previous",
                        icon=":material/skip_previous:",
                        key="prev_step",
                        width="stretch",
                        disabled=st.session_state["step_slider"] <= 0,
                        on_click=_step_prev,
                    ):
                        st.rerun()

                with c_next:
                    if st.button(
                        "Next",
                        icon=":material/skip_next:",
                        key="next_step",
                        width="stretch",
                        disabled=st.session_state["step_slider"] >= max_step,
                        on_click=_step_next,
                    ):
                        st.rerun()

                with c_reset:
                    if st.button(
                        "Reset",
                        icon=":material/replay:",
                        key="reset_step",
                        width="stretch",
                        disabled=st.session_state["step_slider"] == 0,
                        on_click=_reset_steps,
                    ):
                        st.rerun()

                if max_step > 0:
                    selected_step = st.slider(
                        "Move through the solution",
                        min_value=0,
                        max_value=max_step,
                        key="step_slider",
                    )
                else:
                    selected_step = 0
                    st.caption("Target is already satisfied at step 0.")

                current = path[selected_step]
                current_a, current_b = current["state"]

                # Display both jugs
                left, right = st.columns(2)

                with left:
                    render_jug("JUG A", current_a, saved_a)

                with right:
                    render_jug("JUG B", current_b, saved_b)

                st.html(
                    textwrap.dedent(
                        f"""
                        <div class="operation-card">
                            <div class="operation-title">
                                CURRENT OPERATION — STEP {selected_step}
                            </div>
                            <div class="operation-text">
                                {current['action']}
                            </div>
                            <p>
                                Current State: ({current_a}, {current_b})
                            </p>
                        </div>
                        """
                    )
                )

                if selected_step > 0:
                    previous = path[selected_step - 1]
                    st.info(
                        f"Previous state: {previous['state']} "
                        f"→ Current state: {current['state']}"
                    )

                if current_a == saved_target or current_b == saved_target:
                    st.success(
                        f"Target of {saved_target} litres "
                        "has been achieved!"
                    )

                st.divider()

                st.subheader("🧭 Complete State Transition Path")

                for index, item in enumerate(path):
                    state = item["state"]

                    if index == selected_step:
                        st.success(
                            f"▶ Step {index}: {state} — "
                            f"{item['action']}"
                        )
                    else:
                        st.write(
                            f"Step {index}: {state} — "
                            f"{item['action']}"
                        )

            render_animated_solution()

            st.divider()

            _render_search_tree_section(result, saved_a, saved_b)

            st.divider()

            st.subheader("🔍 Search Statistics")

            x, y, z = st.columns(3)

            x.metric(
                "Visited States",
                result["visited_states"]
            )

            y.metric(
                "Maximum Frontier Size",
                result["max_frontier"]
            )

            z.metric(
                "Solution Length",
                result["steps"]
            )

        else:

            st.error(result["reason"])

    else:

        st.info(
            "Configure the jugs and click Solve Puzzle "
            "to see the animated solution."
        )


# ==========================================
# TAB 2: BFS VS DFS COMPARISON
# ==========================================

with compare_tab:

    st.subheader("⚔️ Algorithm Performance Laboratory")

    st.write(
        "Run BFS and DFS on the same puzzle to "
        "compare how they explore the state space."
    )

    st.info(
        f"Current puzzle: Jug A = {capacity_a} L | "
        f"Jug B = {capacity_b} L | Target = {target} L"
    )

    if st.button(
        "🔬 Run BFS vs DFS Experiment",
        use_container_width=True
    ):

        bfs_result = solve_water_jug(
            int(capacity_a),
            int(capacity_b),
            int(target),
            "BFS"
        )

        dfs_result = solve_water_jug(
            int(capacity_a),
            int(capacity_b),
            int(target),
            "DFS"
        )

        st.session_state["comparison"] = {
            "BFS": bfs_result,
            "DFS": dfs_result
        }

        st.session_state["comparison_config"] = (
            int(capacity_a),
            int(capacity_b),
            int(target)
        )

    if "comparison" in st.session_state:

        results = st.session_state["comparison"]

        saved_config = st.session_state[
            "comparison_config"
        ]

        if saved_config != (
            int(capacity_a),
            int(capacity_b),
            int(target)
        ):

            st.warning(
                "The configuration has changed. "
                "Run the experiment again to compare "
                "the updated puzzle."
            )

        elif results["BFS"]["solved"]:

            bfs = results["BFS"]
            dfs = results["DFS"]

            st.success("Experiment completed!")

            # Algorithm summary

            left, right = st.columns(2)

            with left:

                st.markdown("### 🔵 BFS")

                st.metric(
                    "Solution Steps",
                    bfs["steps"]
                )

                st.metric(
                    "Explored States",
                    bfs["explored_states"]
                )

                st.metric(
                    "Execution Time",
                    f"{bfs['execution_time'] * 1000:.3f} ms"
                )

            with right:

                st.markdown("### 🟣 DFS")

                if dfs["solved"]:

                    st.metric(
                        "Solution Steps",
                        dfs["steps"]
                    )

                    st.metric(
                        "Explored States",
                        dfs["explored_states"]
                    )

                    st.metric(
                        "Execution Time",
                        f"{dfs['execution_time'] * 1000:.3f} ms"
                    )

                else:

                    st.warning("DFS did not find a solution.")

            st.divider()

            if dfs["solved"]:

                st.subheader("📈 Performance Comparison")

                chart_left, chart_right = st.columns(2)

                with chart_left:

                    comparison_chart(
                        "Explored States",
                        bfs["explored_states"],
                        dfs["explored_states"],
                        "Number of states"
                    )

                with chart_right:

                    comparison_chart(
                        "Solution Length",
                        bfs["steps"],
                        dfs["steps"],
                        "Number of operations"
                    )

                comparison_chart(
                    "Execution Time",
                    bfs["execution_time"] * 1000,
                    dfs["execution_time"] * 1000,
                    "Milliseconds"
                )

                st.divider()

                st.subheader("🧠 Experiment Analysis")

                if bfs["steps"] <= dfs["steps"]:

                    st.success(
                        "BFS found a solution with no more "
                        "operations than DFS."
                    )

                st.write(
                    f"**BFS path:** "
                    f"{' → '.join(str(x['state']) for x in bfs['path'])}"
                )

                st.write(
                    f"**DFS path:** "
                    f"{' → '.join(str(x['state']) for x in dfs['path'])}"
                )

                st.caption(
                    "Execution time depends on your computer "
                    "and system load. Repeat the experiment "
                    "to observe runtime variation."
                )

        else:

            st.error(
                "This puzzle does not have a solution "
                "under the current target condition."
            )


# ==========================================
# TAB 3: AI CONCEPTS
# ==========================================

with about_tab:

    st.subheader("🧠 Understanding the AI behind JugLab")

    st.markdown("""
    ### 1. State Representation

    Each state is represented as:

    ` (A, B) `

    - A = Water in Jug A
    - B = Water in Jug B

    ### 2. Initial State

    `(0, 0)` — Both jugs start empty.

    ### 3. Goal State

    `A == Target OR B == Target`

    ### 4. Six Possible Operations

    1. Fill Jug A
    2. Fill Jug B
    3. Empty Jug A
    4. Empty Jug B
    5. Pour Jug A into Jug B
    6. Pour Jug B into Jug A

    ### 5. Breadth-First Search

    BFS uses a FIFO queue and explores states
    level by level.

    It guarantees the minimum number of operations
    when every operation has equal cost.

    ### 6. Depth-First Search

    DFS uses a LIFO stack and explores a path deeply
    before backtracking.

    It does not guarantee a shortest solution.

    ### 7. Solvability Condition

    For a positive target that must fit in one jug:

    `Target <= max(A, B)`

    and

    `Target % gcd(A, B) == 0`

    ### 8. Complexity

    Number of possible states:

    `(Capacity A + 1) × (Capacity B + 1)`

    BFS and DFS have time and space complexity
    O(A × B) for this bounded state space.
    """)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "JUGLAB ADVANCED EDITION | "
    "CLASSICAL ARTIFICIAL INTELLIGENCE | "
    "BUILT WITH PYTHON & STREAMLIT"
)

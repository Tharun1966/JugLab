# 💧 JugLab — Intelligent Water Jug Solver

An interactive Classical AI state-space search laboratory for the classic **Water Jug Problem**, built with Python and Streamlit. JugLab lets you solve custom jug configurations using **Breadth-First Search (BFS)** and **Depth-First Search (DFS)**, watch animated water-level transitions step by step, inspect the live **AI Search Tree**, and benchmark both algorithms side by side.

---

## ✨ Features

### 🧪 Interactive Solver
- **Configurable Puzzle Sidebar:** Set Jug A capacity (`1–100 L`), Jug B capacity (`1–100 L`), and Target quantity (`0–100 L`).
- **Animated Jug Visualization:** Smooth CSS-animated water levels (powered by `st.components.v2`) with **Play / Pause**, **Previous**, **Next**, **Reset**, and interactive slider controls.
- **Operation Card & Transition Path:** Tracks the active operation, previous/current `(A, B)` states, target achievement banner, and full step-by-step route.

### 🌳 Interactive AI Search Tree
Distinguishes between the **search tree** (every state discovered while searching) and the **final solution path** (the winning route from `(0, 0)` to the target):
- **Green node:** Target reached
- **Blue node:** Explored state
- **Grey node:** Discovered in the frontier, not yet explored
- **Arrows & labels:** Directed transitions between `(A, B)` jug-state nodes
- **Interactive controls:**
  - Pan, zoom, and hover tooltips for transition details
  - Click any node to inspect Jug A / Jug B amounts, tree depth, exploration order, incoming action, and whether it lies on the solution path
  - Switch between **Final Search Tree** and **Step-by-Step Search Replay** to watch BFS or DFS expand nodes one by one
  - Toggle **Highlight final solution path** on or off

### 📊 BFS vs DFS Laboratory
- Runs **BFS** and **DFS** on the same puzzle configuration and compares:
  - **Solution Steps**
  - **Explored States**
  - **Execution Time (ms)**
- Visualizes differences with side-by-side metrics, Matplotlib comparison charts, and path outputs.

### 🧠 AI Concepts
Built-in reference covering state representation `(A, B)`, the six jug operations, BFS vs. DFS search behavior, the mathematical solvability condition, and state-space complexity.

---

## 📁 Project Structure

```text
JugLab/
├── app.py              # Streamlit UI, animated jug component, ECharts search tree & tabs
├── solver.py           # BFS / DFS water jug solver, solvability check, and search tree trace
├── requirements.txt    # Python dependencies (streamlit, matplotlib)
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+ (tested with Python 3.11 and Streamlit 1.68)

### Installation

1. **Create and activate a virtual environment**

   On Windows (PowerShell):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   On macOS / Linux:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app**
   ```bash
   streamlit run app.py
   ```
   Or run directly from the virtual environment without activating:
   ```powershell
   .\venv\Scripts\streamlit.exe run app.py
   ```

   Then open `http://localhost:8501` in your browser.

---

## 🧠 How the Search Works

- **State Representation:** `(A, B)` where `A` is the water in Jug A and `B` is the water in Jug B, starting from `(0, 0)`.
- **Goal Condition:** `A == Target` or `B == Target`.
- **Allowed Operations:**
  1. Fill Jug A
  2. Fill Jug B
  3. Empty Jug A
  4. Empty Jug B
  5. Pour A into B
  6. Pour B into A
- **Solvability Condition:** A positive target is reachable if and only if:
  - `Target <= max(Capacity A, Capacity B)`
  - `Target % gcd(Capacity A, Capacity B) == 0`
- **Algorithms:**
  - **BFS** uses a FIFO queue (`collections.deque`) and explores level by level, guaranteeing the minimum number of operations.
  - **DFS** uses a LIFO stack (`list`) and explores deep branches before backtracking, which often reaches a solution with a different exploration footprint and path length.

# 💧 Water Jug Problem Solver

An intelligent AI solver for arbitrary 2-jug and 3-jug problem configurations under **non-uniform water-conservation action costs**, bridging **Classical State-Space Search**, **Supervised Machine Learning Heuristics**, and **Mathematical Optimization**.

Developed for **CSC 2105: Artificial Intelligence** at the **Faculty of Computers and Information Systems, Egyptian Chinese University**.

---

## ⚖️ Non-Uniform Water-Conservation Cost Model

To differentiate step-optimal search (**BFS**) from cost-optimal search (**UCS** / **A\***) and bounded-suboptimal search (**Weighted A\***), actions have physically realistic non-uniform costs (`problem.py`):

- **Fill jug $i$:** `caps[i] - state[i]` (liters drawn from tap, $\ge 1$)
- **Empty jug $i$:** `state[i]` (liters wasted down drain, $\ge 1$)
- **Pour jug $i \to j$:** `1` (cheap transfer reusing existing water)

This produces genuine trade-offs: e.g., on `(3, 11) → 7`, BFS takes 12 steps (cost **40**), UCS and A\* find a 14-step path costing only **36** (`cost(UCS) == cost(A*) <= cost(BFS)`), and Weighted A\* (`w = 2.5`) expands fewer nodes (**21** vs 23/25).

---

## 🌟 Key Highlights & The 3 AI Pillars

### 1. 🔍 Searching (9 Algorithms)
- **Uninformed Search:**
  - `BFS` (Breadth-First Search) — Guarantees minimum **step count** (ignores action costs).
  - `DFS` (Depth-First Search) — Linear stack memory with cycle prevention (non-optimal).
  - `UCS` (Uniform-Cost Search / Dijkstra) — Guarantees minimum **total action cost** (`cost(UCS) <= cost(BFS)`).
  - `Bidirectional BFS` — Expands forward (`successors`) and backward from all goals (`predecessors`) to guarantee minimum steps.
- **Informed Search (`best_g` state re-opening for cheaper cost paths):**
  - `A* (Admissible)` — Uses a provably admissible 3-bound heuristic (water deficit, exact 1-step goal check, and 2-jug pure-pour closure) guaranteeing **`cost(A*) == cost(UCS) <= cost(BFS)`** while pruning up to **61%** of UCS nodes (`(8, 5, 3) → 4`: 18 vs 46).
  - `Weighted A* (w ≥ 1.0)` — Minimizes $f(n) = g(n) + w \cdot h(n)$, trading bounded suboptimality ($\text{cost} \le w \cdot \text{cost}^*$) for fewer expanded nodes.
  - `A* + MLP Neural Heuristic` — Guides A\* with a cost-trained neural network, reaching optimal cost on **8/9** benchmarks while pruning up to **63%** of UCS nodes (and **91%** of BFS nodes on `(15, 10, 6) → 8`).
  - `Greedy Best-First (+ MLP)` — Minimizes $h(n)$ only for minimal node expansion.
  - `IDA* (Admissible)` — $O(d)$ memory-bounded search with full active-path `in_path` cycle pruning, guaranteeing optimal cost.

### 2. 🧠 Learning (Neural Cost Heuristic)
- **Self-Supervised Labeling:** Multi-source backwards **Dijkstra** (`learning/dataset.py`) computes exact minimum remaining action costs $c^*(n)$ for **145,500 state configurations** (`data/dataset.csv`).
- **Permutation-Invariant 16-Feature Schema (`learning/features.py`):** Jug `(capacity, amount)` pairs are sorted ascending and zero-padded to `MAX_JUGS = 3` so `(8, 5, 3)` and `(3, 5, 8)` yield identical vectors:
  - `cap1..3`, `target`, `n_jugs`, `gcd`
  - `amt1..3`, `diff1..3` (`|amt_i - target|`)
  - `min_diff`, `total_water`, `n_full`, `n_empty`
- **Zero-Leakage Evaluation (`GroupShuffleSplit` by unseen jug configuration):**
  - *Linear Regression:* MAE = 2.543 | $R^2$ = 0.419
  - *Random Forest Regressor:* MAE = 1.493 | $R^2$ = 0.600
  - *Multilayer Perceptron (MLP):* `StandardScaler → 16 → 128 → 64 → 32 → 1` (ReLU, Adam, early stopping) achieving **MAE = 1.184** and **$R^2$ = 0.742** (`models/mlp.joblib`).

### 3. ⚡ Optimization (Pruning & Convergence)
- **Number-Theoretic Solvability:** Instant $O(\log(\min C))$ pre-search pruning via **Bézout's Identity** and Euclidean GCD ($\text{Target} \le \max(C)$ and $\text{Target} \pmod{\gcd(C, \text{Initial})} = 0$).
- **Gradient Descent via Adam:** Optimizes MLP weights minimizing MSE loss on `StandardScaler`-normalized features with early stopping.
- **Runtime Optimizations:** `best_g` stale-entry pruning (with proper re-opening on cheaper `g`), active-path `in_path` cycle sets in IDA\*, per-state heuristic caching, and startup model warm-up.

---

## 🖥️ Interactive Web GUI

Launch the dark-mode animated web visualizer:
```bash
python app.py
```
Then open `http://127.0.0.1:5000`:
- Supports **2-Jug** and **3-Jug** setups, **custom initial water levels**, and tunable **Weighted A\* multiplier ($w$)**.
- **Live "Compare All 9 Algorithms" Mode (`POST /compare`):** Side-by-side table showing Steps (`Min Steps`), Total Cost (`Optimal Cost`, `-X vs BFS`), Nodes Expanded (`-X% vs UCS`), Time (ms), and one-click **▶ Visualize**.
- Smooth fluid animations, per-step `+{cost}` badges, **↺ Reset** playback & **↺ Reset All** controls, clean multi-replay support, and instant Bézout/GCD error alerts.

---

## ⌨️ Command Line Usage (CLI) & Testing

```bash
# Compare UCS vs Weighted A* on (3, 11) -> 7
python cli.py --caps 3 11 --target 7 --algo ucs
python cli.py --caps 3 11 --target 7 --algo wastar --weight 2.5

# 3-Jug problem with custom initial state using admissible A*
python cli.py --caps 8 5 3 --initial 8 0 0 --target 4 --algo astar

# Run full verification suite (admissibility, optimality, re-opening, ML invariance, Flask API)
python test_search.py

# Run benchmark suite (outputs results.csv and 4-panel charts.png)
python experiments.py
```

---

## 📂 Project Structure

```
water_jug/
├── app.py                  # Flask REST backend (/solve and /compare endpoints)
├── cli.py                  # Command-line interface (--algo, --weight, --initial)
├── create_presentation.py  # 12-slide presentation generator (python-pptx)
├── experiments.py          # 9-algorithm benchmark suite & 4-panel chart generator
├── heuristics.py           # Provably admissible 3-bound heuristic & MLP wrapper
├── presentation.pptx       # 12-slide ready-to-present deck
├── problem.py              # Non-uniform cost model, successors & reverse predecessors
├── requirements.txt        # Python package dependencies
├── results.csv             # Benchmark results table (Steps, Cost, Nodes, Time)
├── solvability.py          # Generalized GCD / Bézout's identity solvability engine
├── Team_Study_Guide.pdf    # 9-page illustrated team study guide & Q&A bank
├── test_search.py          # Automated verification suite
│
├── data/
│   └── dataset.csv         # 145,500 backwards-Dijkstra cost-labeled states
│
├── learning/
│   ├── dataset.py          # Multi-source backwards Dijkstra generator
│   ├── features.py         # Permutation-invariant 16-feature extractor
│   └── train.py            # Linear, RandomForest, and Adam MLP trainer
│
├── models/
│   ├── mlp.joblib          # Serialized StandardScaler + MLP cost pipeline
│   └── rf.joblib           # Compatibility copy of best model
│
├── search/
│   ├── bidirectional.py    # Bidirectional BFS (forward + exact reverse edges)
│   ├── common.py           # SearchResult (steps, cost, step_costs) & reconstruct
│   ├── informed.py         # A*, Weighted A*, Greedy Best-First, IDA* (best_g re-opening)
│   └── uninformed.py       # BFS, DFS, and UCS (Dijkstra)
│
└── templates/
    └── index.html          # Dark-mode visualizer, Reset/Replay controls & 9-algo comparator
```

---

## 📦 Installation & Setup

```bash
git clone https://github.com/yousefeldaly0/water-jug-solver.git
cd water-jug-solver
pip install -r requirements.txt
python app.py
```

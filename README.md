# 💧 Water Jug Problem Solver

An intelligent AI solver for arbitrary 2-jug and 3-jug problem configurations, bridging **Classical State-Space Search**, **Supervised Machine Learning Heuristics**, and **Mathematical Optimization**.

Developed for **CSC 2105: Artificial Intelligence** at the **Faculty of Computers and Information Systems, Egyptian Chinese University**.

---

## 🌟 Key Highlights & The 3 AI Pillars

### 1. 🔍 Searching (Exploration Engines)
- **Uninformed Search:**
  - `BFS` (Breadth-First Search) — Guarantees the shortest path in uniform-cost graphs.
  - `DFS` (Depth-First Search) — Linear stack memory with cycle prevention.
  - `Bidirectional BFS` — Expands simultaneously from the initial state (using forward transitions) and all goal states (using exact inverse transitions via `WaterJugProblem.predecessors`), guaranteeing valid optimal paths.
- **Informed Search:**
  - `A* Search` — Minimizes $f(n) = g(n) + h(n)$, supporting both a provably admissible classic heuristic ($h \le 1 \le h^*$) and the learned MLP neural heuristic.
  - `Greedy Best-First` — Fast exploratory search driven solely by $h(n)$.
  - `IDA*` (Iterative Deepening A*) — Combines A*'s heuristic guidance with $O(d)$ recursion-stack memory and full active-path cycle detection.

### 2. 🧠 Learning (Neural Heuristic Function)
- **Self-Supervised Labeling:** Multi-source backwards BFS computes exact shortest-path step distances $h^*(n)$ for **145,500 state configurations** (`data/dataset.csv`).
- **Feature Engineering:** 16 unified domain features padded to `MAX_JUGS = 3`:
  - `cap1..3`, `target`, `n_jugs`, `gcd`
  - `amt1..3`, `diff1..3` (`|amt_i - target|`)
  - `min_diff`, `total_water`, `n_full`, `n_empty`
- **Zero-Leakage Evaluation (`GroupShuffleSplit` by unseen jug configuration):**
  - *Linear Regression:* MAE = 1.158 | $R^2$ = 0.448
  - *Random Forest Regressor:* MAE = 0.685 | $R^2$ = 0.685
  - *Multilayer Perceptron (MLP):* `StandardScaler -> 16 -> 128 -> 64 -> 32 -> 1` (ReLU, Adam, early stopping) achieving MAE = **0.495** and $R^2$ = **0.756** (saved at `models/rf.joblib`).
  - **Search Reduction:** Prunes up to **71% of node expansions** compared to standard BFS (e.g., `(11, 8, 5) -> 7`: 119 BFS nodes down to 35 A\*+MLP nodes).

### 3. ⚡ Optimization (Pruning & Convergence)
- **Number-Theoretic Solvability:** Instant $O(\log(\min C))$ pre-search pruning using **Bézout's Identity** and Euclidean GCD ($\text{Target} \le \max(C)$ and $\text{Target} \pmod{\gcd(C, \text{Initial})} = 0$).
- **Gradient Descent via Adam:** Optimizes MLP weights minimizing Mean Squared Error (MSE) loss with validation-based early stopping.
- **Graph Search Closed Set & Caching:** $O(1)$ hash-set visited tracking eliminates redundant expansions and cycles, while per-state heuristic caching avoids repeated neural inference.

---

## 🖥️ Interactive Web GUI

The system includes a dark-mode animated web visualizer with live fluid transitions:
- Supports **2-Jug** and **3-Jug** setups with custom capacities, target, and **custom initial water levels**.
- **Live "Compare All 7 Algorithms" Mode:** Runs all 7 algorithms side-by-side on any custom input, displaying Steps (`Optimal` badge), Nodes Expanded (`% pruned vs BFS`), execution time, and one-click animation of any algorithm's solution.
- Step-by-step playback controls (Play, Pause, Prev, Next, 4 speed modes) and instant solvability validation alerts.

### Launching the Web GUI:
```bash
python app.py
```
Then navigate to `http://127.0.0.1:5000` in your web browser.

---

## ⌨️ Command Line Usage (CLI)

```bash
# 2-Jug with A* + MLP Neural Network
python cli.py --caps 4 5 --target 3 --algo astar

# 2-Jug with IDA* Search
python cli.py --caps 4 5 --target 3 --algo idastar

# 3-Jug problem with custom initial state
python cli.py --caps 8 5 3 --initial 8 0 0 --target 4 --algo astar

# Compare with Bidirectional BFS
python cli.py --caps 11 8 5 --target 7 --algo bidirectional
```

---

## 📊 Benchmarks & Visualizations

Run the automated evaluation suite:
```bash
python experiments.py
```
- Outputs tabular results to `results.csv`.
- Generates comparative charts for Solution Length, Nodes Expanded (log scale), and Time (log scale) to `charts.png`.

---

## 📂 Project Structure

```
water_jug/
├── app.py                  # Flask REST backend (/solve and /compare endpoints)
├── cli.py                  # Command-line interface
├── create_presentation.py  # 12-slide presentation generator (python-pptx)
├── experiments.py          # Empirical benchmark suite & chart generator
├── heuristics.py           # Classic admissible & MLP learned heuristics
├── presentation.pptx       # Ready-to-present 12-slide deck
├── problem.py              # State representation, successors & reverse predecessors
├── requirements.txt        # Python package dependencies
├── results.csv             # Benchmark results table
├── solvability.py          # GCD / Bézout's identity solvability engine
│
├── data/
│   └── dataset.csv         # 145,500 labeled state configurations
│
├── learning/
│   ├── dataset.py          # Backwards multi-source BFS generator
│   ├── features.py         # 16-dimensional unified feature extractor
│   └── train.py            # Linear, RandomForest, and Adam MLP trainer
│
├── models/
│   └── rf.joblib           # Serialized pre-trained StandardScaler + MLP pipeline
│
├── search/
│   ├── bidirectional.py    # Bidirectional BFS (forward + exact reverse edges)
│   ├── common.py           # SearchResult dataclass & path reconstruction
│   ├── informed.py         # A*, Greedy Best-First, IDA*
│   └── uninformed.py       # BFS and DFS
│
└── templates/
    └── index.html          # Interactive dark-mode web visualizer & live comparator
```

---

## 📦 Installation & Setup

```bash
git clone <repo-url>
cd water_jug
pip install -r requirements.txt
python app.py
```

# 💧 Water Jug Problem Solver

An intelligent AI solver for arbitrary 2-jug and 3-jug problem configurations, bridging **Classical State-Space Search**, **Supervised Machine Learning Heuristics**, and **Mathematical Optimization**.

Developed for **CSC 2105: Artificial Intelligence** at the Faculty of Computing, Egyptian Chinese University.

---

## 🌟 Key Highlights & The 3 AI Pillars

### 1. 🔍 Searching (Exploration Engines)
- **Uninformed Search:**
  - `BFS` (Breadth-First Search) — Guarantees the shortest path in uniform-cost graphs.
  - `DFS` (Depth-First Search) — Linear stack memory with cycle prevention.
  - `Bidirectional BFS` — Collapses search frontier from $b^d$ to $2b^{d/2}$ by expanding simultaneously from $(0, 0)$ and goal sets.
- **Informed Search:**
  - `A* Search` — Minimizes $f(n) = g(n) + h(n)$ with optimal goal guarantees under admissible heuristics.
  - `Greedy Best-First` — Fastest exploratory search driven by $h(n)$.
  - `IDA*` (Iterative Deepening A*) — Combines A*'s heuristic power with DFS's $O(d)$ linear memory efficiency.

### 2. 🧠 Learning (Neural Heuristic Function)
- **Self-Supervised Labeling:** Multi-source backwards BFS computes exact shortest-path step distances $h^*(n)$ for **145,500 state configurations** (`data/dataset.csv`).
- **Feature Engineering:** 16 domain features capturing liquid levels, remaining capacities, target proximity, and fill ratios.
- **Model Hierarchy:**
  - *Linear Regression:* MAE = 1.158 | $R^2$ = 0.448
  - *Random Forest Regressor:* MAE = 0.685 | $R^2$ = 0.685
  - *Multilayer Perceptron (MLP):* Architecture `16 -> 128 -> 64 -> 32 -> 1` with ReLU activations achieving MAE = **0.495** and $R^2$ = **0.756**. Saved at `models/rf.joblib`.
  - **Search Reduction:** Prunes up to **71% of node expansions** compared to standard BFS.

### 3. ⚡ Optimization (Pruning & Convergence)
- **Number-Theoretic Solvability:** Instant $O(\log(\min(C)))$ pre-search validation using **Bézout's Identity** and the Extended Euclidean Algorithm ($\text{Target} \le \max(C)$ and $\text{Target} \pmod{\gcd(C)} = 0$).
- **Gradient Descent via Adam:** Weight optimization of the MLP minimizing Mean Squared Error (MSE) loss.
- **Graph Search Closed Set:** Hash-set visited list eliminating redundant expansions and cycles in $O(1)$ time.

---

## 🖥️ Interactive Web GUI

The system includes a dark-mode animated web visualizer with realistic fluid dynamics:
- Supports both **2-Jug** and **3-Jug** setups with custom capacities, target, and **custom initial states**.
- Step-by-step playback controls (Play, Pause, Prev, Next, Speed slider).
- Real-time performance metrics (Step count, Node expansions, Milliseconds elapsed).
- Automatic solvability rejection alert.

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
- Generates comparative bar charts for Steps, Nodes Expanded, and Time to `charts.png`.

---

## 📂 Project Structure

```
water_jug/
├── app.py                  # Flask REST backend server
├── cli.py                  # Command-line interface
├── create_presentation.py  # Presentation deck generator (python-pptx)
├── experiments.py          # Empirical benchmark suite
├── heuristics.py           # Classic & Neural heuristic functions
├── presentation.pptx       # 12-slide ready-to-present lecture deck
├── problem.py              # State representation & action model
├── requirements.txt        # Python package dependencies
├── results.csv             # Benchmark results table
├── solvability.py          # GCD / Bézout's identity solvability engine
│
├── data/
│   └── dataset.csv         # 145,500 labeled state transitions
│
├── learning/
│   ├── dataset.py          # Backwards multi-source BFS generator
│   ├── features.py         # 16-dimensional feature extractor
│   └── train.py            # Gradient descent MLP trainer
│
├── models/
│   └── rf.joblib           # Serialized pre-trained MLP model
│
├── search/
│   ├── bidirectional.py    # Bidirectional BFS
│   ├── common.py           # SearchResult dataclass & path reconstruction
│   ├── informed.py         # A*, Greedy Best-First, IDA*
│   └── uninformed.py       # BFS and DFS
│
└── templates/
    └── index.html          # Interactive dark-mode web visualizer
```

---

## 📦 Installation & Setup

```bash
git clone <repo-url>
cd water_jug
pip install -r requirements.txt
python app.py
```

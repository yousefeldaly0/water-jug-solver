import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE


def create_deck():
    prs = Presentation()
    # 16:9 widescreen layout
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Color palette
    BG_COLOR = RGBColor(15, 23, 42)        # Slate 900
    CARD_BG = RGBColor(30, 41, 59)         # Slate 800
    CARD_BORDER = RGBColor(51, 65, 85)     # Slate 700
    TEXT_LIGHT = RGBColor(248, 250, 252)   # Slate 50
    TEXT_MUTED = RGBColor(148, 163, 184)   # Slate 400
    ACCENT_CYAN = RGBColor(56, 189, 248)   # Cyan 400
    ACCENT_GREEN = RGBColor(52, 211, 153)  # Emerald 400
    ACCENT_GOLD = RGBColor(251, 191, 36)   # Amber 400

    blank_layout = prs.slide_layouts[6]

    def set_slide_background(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = BG_COLOR
        bg.line.fill.background()
        return bg

    def add_header(slide, title_text, category="CSC 2105 • ARTIFICIAL INTELLIGENCE"):
        tb_cat = slide.shapes.add_textbox(Inches(0.8), Inches(0.38), Inches(11.7), Inches(0.35))
        tf_cat = tb_cat.text_frame
        tf_cat.word_wrap = True
        p_cat = tf_cat.paragraphs[0]
        p_cat.text = category.upper()
        p_cat.font.size = Pt(11)
        p_cat.font.bold = True
        p_cat.font.color.rgb = ACCENT_CYAN

        tb_title = slide.shapes.add_textbox(Inches(0.8), Inches(0.72), Inches(11.7), Inches(0.75))
        tf_title = tb_title.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = title_text
        p_title.font.size = Pt(25)
        p_title.font.bold = True
        p_title.font.color.rgb = TEXT_LIGHT

    def add_card(slide, left, top, width, height, title, items, badge="", font_size=12.5):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = CARD_BG
        card.line.color.rgb = CARD_BORDER
        card.line.width = Pt(1.5)

        tb = slide.shapes.add_textbox(left + Inches(0.22), top + Inches(0.18), width - Inches(0.44), height - Inches(0.36))
        tf = tb.text_frame
        tf.word_wrap = True

        p0 = tf.paragraphs[0]
        p0.text = title
        p0.font.size = Pt(17)
        p0.font.bold = True
        p0.font.color.rgb = ACCENT_CYAN

        if badge:
            p_b = tf.add_paragraph()
            p_b.text = f"[{badge}]"
            p_b.font.size = Pt(10)
            p_b.font.bold = True
            p_b.font.color.rgb = ACCENT_GOLD
            p_b.space_after = Pt(5)

        for item in items:
            p = tf.add_paragraph()
            if item == "":
                p.text = ""
                p.font.size = Pt(6)
                p.space_after = Pt(2)
            else:
                prefix = "" if item.startswith("  ") else "•  "
                p.text = f"{prefix}{item}"
                p.font.size = Pt(font_size)
                p.font.color.rgb = TEXT_LIGHT
                p.space_after = Pt(3.5)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 1: Title Slide
    # ══════════════════════════════════════════════════════════════════
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_background(s1)

    tb1 = s1.shapes.add_textbox(Inches(1.1), Inches(1.55), Inches(11.1), Inches(4.5))
    tf1 = tb1.text_frame
    tf1.word_wrap = True

    p_badge = tf1.paragraphs[0]
    p_badge.text = "EGYPTIAN CHINESE UNIVERSITY • FACULTY OF COMPUTERS AND INFORMATION SYSTEMS"
    p_badge.font.size = Pt(13)
    p_badge.font.bold = True
    p_badge.font.color.rgb = ACCENT_CYAN
    p_badge.space_after = Pt(14)

    p_main = tf1.add_paragraph()
    p_main.text = "Water Jug Problem Solver"
    p_main.font.size = Pt(46)
    p_main.font.bold = True
    p_main.font.color.rgb = TEXT_LIGHT
    p_main.space_after = Pt(10)

    p_sub = tf1.add_paragraph()
    p_sub.text = "Intelligent AI System Combining State-Space Search, Supervised Learning & Optimization"
    p_sub.font.size = Pt(20)
    p_sub.font.color.rgb = ACCENT_GREEN
    p_sub.space_after = Pt(34)

    p_meta = tf1.add_paragraph()
    p_meta.text = (
        "Course: CSC 2105 — Artificial Intelligence (Level 2, Fall 2026/2027)\n"
        "Instructors: Assoc. Prof. Mahmoud Emam  •  Asst. Prof. Sara Abdelghafar  •  Asst. Prof. Asmaa Elsaid\n\n"
        "Group #: [Enter Group #]\n"
        "Team Members: [Add 7–10 Student Names & IDs]"
    )
    p_meta.font.size = Pt(14)
    p_meta.font.color.rgb = TEXT_MUTED

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 2: Project Overview & 3 Pillars
    # ══════════════════════════════════════════════════════════════════
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_background(s2)
    add_header(s2, "Project Objectives & The 3 AI Pillars")

    add_card(s2, Inches(0.8), Inches(1.75), Inches(3.6), Inches(4.9),
             "1. SEARCHING",
             ["Solves arbitrary 2-Jug & 3-Jug configurations (including custom initial states).",
              "Uninformed: BFS, DFS, Bidirectional BFS (with exact reverse transitions).",
              "Informed: A* (Classic & Neural), Greedy Best-First, IDA*.",
              "Verifies valid Fill, Empty, and Pour sequences with cycle prevention."],
             badge="EXPLORATION ENGINE")

    add_card(s2, Inches(4.85), Inches(1.75), Inches(3.6), Inches(4.9),
             "2. LEARNING",
             ["Supervised regression estimating remaining steps h*(n).",
              "Backwards multi-source BFS labels 145,500 exact state distances.",
              "16 unified domain features padded for 2- and 3-jug generalization.",
              "Compares Linear Regression, Random Forest, and 3-layer MLP (MAE = 0.495)."],
             badge="NEURAL HEURISTIC")

    add_card(s2, Inches(8.9), Inches(1.75), Inches(3.6), Inches(4.9),
             "3. OPTIMIZATION",
             ["Bézout's Identity & GCD solvability check in O(log(min C)).",
              "Adam Gradient Descent minimizing MSE with early stopping.",
              "Closed-set transposition pruning & O(1) heuristic caching.",
              "Live 7-algorithm comparison & animated fluid Web GUI."],
             badge="PRUNING & CONVERGENCE")

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 3: Problem Formulation (PEAS)
    # ══════════════════════════════════════════════════════════════════
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3)
    add_header(s3, "Formal Problem Formulation (PEAS & State Space)")

    add_card(s3, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "PEAS Framework",
             ["Performance Measure: Reach target volume in minimum steps with minimum node expansions and runtime.",
              "Environment: Fully Observable, Deterministic, Static, Discrete, Single-Agent.",
              "Actuators: Fill jug, Empty jug, and Pour from jug i to jug j.",
              "Sensors: Exact discrete water levels in every jug (j1, j2, ..., jk)."],
             badge="AGENT CHARACTERISTICS")

    add_card(s3, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "State Space & Transition Model",
             ["State Representation: Immutable tuple (j1, ..., jk) where 0 <= ji <= Ci.",
              "Initial State: (0, ..., 0) by default, or user-specified initial amounts.",
              "Goal Test: Any jug holds the target volume (target in state).",
              "Operators (branching factor b <= 2k + k(k - 1)):",
              "  1. Fill: Set ji = Ci when ji < Ci.",
              "  2. Empty: Set ji = 0 when ji > 0.",
              "  3. Pour: Transfer min(ji, Cj - jj) from jug i to jug j.",
              "Path Cost: Unit cost c(s, a, s') = 1 per operation."],
             badge="FORMAL GRAPH")

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 4: Mathematical Optimization & Solvability
    # ══════════════════════════════════════════════════════════════════
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_background(s4)
    add_header(s4, "Pillar 3 Optimization: Bézout's Identity & GCD Solvability")

    add_card(s4, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "Number-Theoretic Pruning",
             ["Every Fill, Empty, and Pour operation preserves divisibility by the GCD of capacities and initial water levels:",
              "  a1*C1 + ... + ak*Ck + b1*I1 + ... + bk*Ik = Target",
              "By Bézout's Identity, an integer linear combination exists only if:",
              "  Target % gcd(C1, ..., Ck, I1, ..., Ik) == 0",
              "Capacity Constraint: 0 <= Target <= max(C1, ..., Ck).",
              "Euclidean GCD evaluates this necessary condition in O(log(min C)) time.",
              "Instantly rejects mathematically impossible targets before expanding a single node."],
             badge="ZERO-COST PRUNING")

    add_card(s4, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Practical Examples",
             ["Example 1 (2-Jug Solvable):",
              "  Caps = (3, 5), Init = (0, 0), Target = 4",
              "  gcd(3, 5) = 1 -> 4 % 1 == 0 and 4 <= 5 -> SOLVABLE (6 steps).",
              "",
              "Example 2 (Unsolvable — Pruned at 0 Nodes):",
              "  Caps = (6, 9), Init = (0, 0), Target = 4",
              "  gcd(6, 9) = 3 -> 4 % 3 != 0 -> REJECTED INSTANTLY.",
              "",
              "Example 3 (Custom Initial State):",
              "  Caps = (4, 6), Init = (3, 0), Target = 1",
              "  gcd(4, 6, 3, 0) = 1 -> SOLVABLE (reachable via pouring!)."],
             badge="VERIFIED PROOF")

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 5: Search Algorithms Spectrum
    # ══════════════════════════════════════════════════════════════════
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5)
    add_header(s5, "Pillar 1: Complete Spectrum of Implemented Search Algorithms")

    rows, cols = 8, 5
    left, top, width, height = Inches(0.8), Inches(1.75), Inches(11.7), Inches(5.0)
    table_shape = s5.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    headers = ["Algorithm", "Category", "Time Complexity", "Space Complexity", "Optimality"]
    col_widths = [Inches(2.6), Inches(1.8), Inches(2.4), Inches(2.4), Inches(2.5)]
    for i, w in enumerate(col_widths):
        table.columns[i].width = w

    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = CARD_BG
        p = cell.text_frame.paragraphs[0]
        p.font.bold = True
        p.font.size = Pt(13)
        p.font.color.rgb = ACCENT_CYAN

    data = [
        ["BFS (Breadth-First)", "Uninformed", "O(b^d)", "O(b^d)", "Yes (unit cost)"],
        ["DFS (Depth-First)", "Uninformed", "O(b^m)", "O(b*m)", "No (suboptimal paths)"],
        ["Bidirectional BFS", "Uninformed", "O(b^(d/2))", "O(b^(d/2))", "Yes (reverse edges)"],
        ["A* (Classic Heuristic)", "Informed", "O(b^d) worst", "O(b^d)", "Yes (h <= 1 <= h*)"],
        ["A* (MLP Neural Heuristic)", "Informed (ML)", "Up to 71% fewer nodes", "O(b^d)", "Optimal / Near-optimal"],
        ["Greedy Best-First (MLP)", "Informed (ML)", "O(b^m) worst", "O(b^m)", "No (ignores g(n))"],
        ["IDA* (MLP Neural Heuristic)", "Informed / Memory", "O(b^d) (re-expands)", "O(d) linear stack", "Optimal if h admissible"]
    ]

    for row_idx, row_data in enumerate(data, start=1):
        for col_idx, text in enumerate(row_data):
            cell = table.cell(row_idx, col_idx)
            cell.text = text
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(20, 30, 48) if row_idx % 2 == 0 else CARD_BG
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(11.5)
            p.font.color.rgb = TEXT_LIGHT
            if col_idx == 0:
                p.font.bold = True
                p.font.color.rgb = ACCENT_GREEN if "MLP" in text or "Bidirectional" in text else TEXT_LIGHT

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 6: Machine Learning Heuristic (Pillar 2)
    # ══════════════════════════════════════════════════════════════════
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6)
    add_header(s6, "Pillar 2: Learning the Heuristic with Supervised ML")

    add_card(s6, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "Ground Truth & Exact 16-Feature Schema",
             ["Self-Supervised Labeling (Backwards Multi-Source BFS):",
              "  Builds full reachable graph per config, reverses edges, and computes exact shortest distance h*(n) from all goals.",
              "  Generated 145,500 labeled states across 2-jug (up to 12L) & 3-jug (up to 9L) configs.",
              "16 Unified Features (zero-padded to MAX_JUGS = 3):",
              "  • Capacities & Metadata: cap1..3, target, n_jugs, gcd.",
              "  • State Amounts & Target Gaps: amt1..3, diff1..3 (|amt_i - target|).",
              "  • Aggregates: min_diff, total_water, n_full, n_empty.",
              "Evaluation Split: GroupShuffleSplit (80/20 by config) so test configs are completely unseen."],
             badge="DATASET & FEATURES", font_size=12)

    add_card(s6, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Model Benchmark on Unseen Configs",
             ["Linear Regression (Baseline):",
              "  • MAE = 1.158  |  R² = 0.448",
              "  • Cannot model non-linear pouring step transitions.",
              "",
              "Random Forest Regressor (100 Trees):",
              "  • MAE = 0.685  |  R² = 0.685",
              "  • Stronger non-linear fit, higher inference overhead.",
              "",
              "Multilayer Perceptron (MLP) — SELECTED:",
              "  • Pipeline: StandardScaler -> MLP(128 -> 64 -> 32 -> 1, ReLU).",
              "  • Performance: MAE = 0.495  |  R² = 0.756 (best accuracy).",
              "  • Compact serialized pipeline (~313 KB) with cached predictions."],
             badge="MODEL SELECTION", font_size=12)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 7: Optimization via Gradient Descent & Pruning (Pillar 3)
    # ══════════════════════════════════════════════════════════════════
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7)
    add_header(s7, "Pillar 3: Optimization via Gradient Descent & Search Pruning")

    add_card(s7, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "Gradient Descent Optimization (Adam)",
             ["Objective Function (Mean Squared Error):",
              "  L(w) = (1 / N) * sum_i (h_pred(x_i; w) - h*(x_i))^2",
              "Input Standardization (StandardScaler):",
              "  Zero-mean, unit-variance scaling accelerates gradient convergence.",
              "Adam Optimizer (Adaptive Moment Estimation):",
              "  m_t = beta1 * m_{t-1} + (1 - beta1) * grad",
              "  v_t = beta2 * v_{t-1} + (1 - beta2) * grad^2",
              "  w_{t+1} = w_t - (alpha / (sqrt(v_hat) + eps)) * m_hat",
              "Early Stopping (validation_fraction=0.1, patience=15) converged cleanly at 125 epochs without overfitting."],
             badge="WEIGHT OPTIMIZATION", font_size=12)

    add_card(s7, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Search-Time Efficiency & Pruning",
             ["Non-Negativity Safety Clamp & Caching:",
              "  h_safe(s) = max(0.0, float(MLP(features(s))))",
              "  Per-state dictionary cache avoids duplicate neural inference.",
              "",
              "Graph Search Closed Set (O(1) Hash Lookup):",
              "  Eliminates redundant expansions and cycles in BFS, A*, and Greedy.",
              "",
              "Active-Path Cycle Pruning in IDA*:",
              "  Maintains an O(d) in_path hash set alongside the recursion stack to block all cycles along the active branch."],
             badge="RUNTIME OPTIMIZATION", font_size=12)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 8: Experimental Benchmarks & Charts
    # ══════════════════════════════════════════════════════════════════
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8)
    add_header(s8, "Empirical Evaluation Across 8 Benchmark Configurations")

    if os.path.exists("charts.png"):
        s8.shapes.add_picture("charts.png", Inches(0.6), Inches(1.85), width=Inches(7.7))

    add_card(s8, Inches(8.5), Inches(1.7), Inches(4.2), Inches(5.2),
             "Key Benchmark Findings",
             ["Massive Search Space Pruning:",
              "  (11, 8, 5) -> 7: BFS 119 nodes vs A*+MLP 35 nodes (71% pruned!).",
              "  (8, 5, 3) -> 4: BFS 72 vs A*+MLP 35 (51% pruned) & Bidirectional 53.",
              "",
              "Path Optimality:",
              "  BFS, Bidirectional BFS, and A*+Classic achieve optimal length on 7/7 solved cases.",
              "  A*+MLP matches optimal BFS on 6/7 cases (3 vs 2 steps on (10,7,4)->6 due to slight neural overestimation).",
              "",
              "Unsolvable Pruning:",
              "  (6, 9) -> 4 rejected in 0 nodes by GCD check."],
             badge="EMPIRICAL RESULTS", font_size=11.5)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 9: Interactive Web GUI & Live Comparison
    # ══════════════════════════════════════════════════════════════════
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9)
    add_header(s9, "Interactive Web GUI & Live 7-Algorithm Comparator")

    if os.path.exists("gui_screenshot.png"):
        s9.shapes.add_picture("gui_screenshot.png", Inches(0.8), Inches(1.75), height=Inches(5.0))

    add_card(s9, Inches(6.7), Inches(1.75), Inches(5.8), Inches(5.0),
             "System Architecture & Interactive Features",
             ["Full-Stack Flask Architecture:",
              "  • /solve endpoint runs any chosen algorithm.",
              "  • /compare endpoint benchmarks all 7 algorithms side-by-side live!",
              "",
              "Live Algorithm Comparison Table:",
              "  • Displays Steps (with Optimal badge), Nodes Expanded (% pruned vs BFS), and Time (ms).",
              "  • One-click 'Visualize' loads any algorithm's path into the animation.",
              "",
              "Animated Fluid Visualizer & Validation:",
              "  • Supports 2 or 3 jugs + custom initial water levels.",
              "  • Step controls (Prev, Play/Pause, Next, 4 speed modes).",
              "  • Instant Bézout/GCD error alert on unsolvable inputs."],
             badge="LIVE DEMO READY", font_size=12)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 10: Technical Challenges & Proposed Solutions (Rubric Core)
    # ══════════════════════════════════════════════════════════════════
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10)
    add_header(s10, "Technical Challenges & Proposed Engineering Solutions")

    add_card(s10, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "Challenges Encountered",
             ["1. Directed (Non-Symmetric) State Transitions:",
              "   Water jug actions are one-way (e.g., Fill cannot simply be reversed by calling successors()), which breaks naive Bidirectional BFS.",
              "",
              "2. Dense Graph Cycles & IDA* Re-expansion:",
              "   Cyclic pour/fill loops trap naive DFS; simple 2-step backtracking checks still allow longer cycles in IDA*.",
              "",
              "3. Generalizing Across 2- & 3-Jug Setups:",
              "   Different jug counts produce variable state dimensions, and random sampling skews label distributions.",
              "",
              "4. Custom Initial States & Solvability:",
              "   Standard gcd(capacities) falsely rejects solvable puzzles starting from non-zero initial volumes."],
             badge="CHALLENGES", font_size=11.5)

    add_card(s10, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Implemented Solutions",
             ["1. Exact Inverse Operator Model:",
              "   Added WaterJugProblem.predecessors(state) for Fill, Empty, and Pour so Bidirectional BFS always returns legal, optimal paths.",
              "",
              "2. O(1) Hash Closed Sets & Active-Path Tracking:",
              "   Immutable tuple states in visited sets for BFS/A*/Greedy, plus an O(d) in_path set in IDA* blocking all path cycles.",
              "",
              "3. Padded 16-Feature Schema + Backwards BFS:",
              "   Zero-padded representation (MAX_JUGS=3) trained on 145,500 exact h*(n) labels with GroupShuffleSplit & StandardScaler.",
              "",
              "4. Generalized Bézout/GCD Check:",
              "   Extended solvability to target % gcd(capacities + initial) == 0."],
             badge="SOLUTIONS", font_size=11.5)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 11: Design Trade-offs & Key AI Insights
    # ══════════════════════════════════════════════════════════════════
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11)
    add_header(s11, "Design Trade-offs & Key AI Insights")

    add_card(s11, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "Search & Heuristic Trade-offs",
             ["Admissibility vs. Pruning Power:",
              "  • Classic h = min_diff / max_cap is strictly <= 1 <= h*, guaranteeing optimality but offering weak guidance.",
              "  • MLP closely tracks h* (MAE 0.495), cutting up to 71% of nodes with only rare 1-step suboptimality.",
              "",
              "Memory vs. Time (A* vs. IDA*):",
              "  • A* stores visited states in O(b^d) RAM to avoid re-expanding transpositions.",
              "  • IDA* uses O(d) memory, but on dense cyclic 3-jug graphs re-expands shared states (e.g., 8,172 nodes on (8,5,3)->4)."],
             badge="ALGORITHMIC INSIGHTS", font_size=12)

    add_card(s11, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Learning & Efficiency Trade-offs",
             ["Neural Overhead vs. State-Space Scale:",
              "  • On tiny 2-jug graphs, raw BFS finishes in <0.1 ms, faster than neural matrix multiplications (~2–5 ms).",
              "  • As branching factor grows (3+ jugs), fewer node expansions make learned heuristics increasingly valuable.",
              "",
              "Zero-Leakage Generalization:",
              "  • Splitting train/test by jug configuration (GroupShuffleSplit) proves the MLP generalizes to unseen capacities like (13, 17) and (11, 8, 5).",
              "",
              "Pre-Search Math Pruning:",
              "  • Combining exact number theory (GCD) with learned search gives the best of symbolic and statistical AI."],
             badge="ML & OPTIMIZATION", font_size=12)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 12: Conclusion & Future Work
    # ══════════════════════════════════════════════════════════════════
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12)
    add_header(s12, "Conclusion & Future Work")

    add_card(s12, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "Conclusion",
             ["Built a complete, modular AI solver bridging classical search, supervised ML, and mathematical optimization.",
              "All 7 algorithms verified for 100% path legality across 2-jug, 3-jug, and custom-initial-state test cases.",
              "MLP neural heuristic achieves MAE = 0.495 / R² = 0.756 on unseen configurations and prunes up to 71% of BFS node expansions.",
              "Interactive Flask Web GUI + Live 7-Algorithm Comparator makes algorithmic trade-offs immediately transparent."],
             badge="SUMMARY", font_size=12.5)

    add_card(s12, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Future Enhancements",
             ["Asymmetric Lower-Bound Loss:",
              "  Penalize overestimation more heavily during MLP training to move closer to strict admissibility.",
              "",
              "Weighted A* (f = g + w * h):",
              "  Expose a tunable weight slider in the UI to trade off optimality vs. speed interactively.",
              "",
              "Transposition Tables & k-Jug Scaling:",
              "  Add bounded transposition caching for IDA* and permutation-invariant DeepSets/GNN architectures for arbitrary k jugs."],
             badge="NEXT STEPS", font_size=12.5)

    output_path = "presentation.pptx"
    prs.save(output_path)
    print(f"Presentation saved successfully to {os.path.abspath(output_path)}")


if __name__ == "__main__":
    create_deck()

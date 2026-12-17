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
    p_sub.text = "Non-Uniform Cost State-Space Search, Supervised ML Heuristics & Optimization"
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
             "1. SEARCHING (9 Algorithms)",
             ["Non-uniform water costs differentiate step-optimal vs. cost-optimal search.",
              "Uninformed: BFS, DFS, UCS (Dijkstra), Bidirectional BFS (reverse edges).",
              "Informed: A* (Admissible), Weighted A* (w=2.5), A*+MLP, Greedy+MLP, IDA*.",
              "Guarantees cost(UCS) == cost(A*) <= cost(BFS) via best_g re-opening."],
             badge="EXPLORATION ENGINE", font_size=12)

    add_card(s2, Inches(4.85), Inches(1.75), Inches(3.6), Inches(4.9),
             "2. LEARNING (Cost Regressor)",
             ["Supervised ML predicts exact remaining optimal cost c*(n).",
              "Multi-source backwards Dijkstra labels 145,500 reachable states.",
              "16 permutation-invariant features (sorted & zero-padded to 3 jugs).",
              "3-layer ReLU MLP achieves MAE = 1.184, R² = 0.742 on unseen configs."],
             badge="NEURAL COST HEURISTIC", font_size=12)

    add_card(s2, Inches(8.9), Inches(1.75), Inches(3.6), Inches(4.9),
             "3. OPTIMIZATION",
             ["Bézout's Identity & GCD solvability check in O(log(min C)).",
              "Adam Gradient Descent minimizing MSE with StandardScaler & early stopping.",
              "best_g stale-entry pruning, IDA* active-path sets & O(1) heuristic caching.",
              "Interactive Flask GUI with live 9-algorithm comparator & replay/reset."],
             badge="PRUNING & CONVERGENCE", font_size=12)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 3: Problem Formulation (PEAS & Non-Uniform Costs)
    # ══════════════════════════════════════════════════════════════════
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_background(s3)
    add_header(s3, "Formal Problem Formulation (PEAS & Non-Uniform Action Costs)")

    add_card(s3, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "PEAS & State Space",
             ["Performance Measure: Minimize total water cost (UCS/A*), step count (BFS), and node expansions.",
              "Environment: Fully Observable, Deterministic, Static, Discrete, Single-Agent.",
              "State Representation: Immutable tuple (j1, ..., jk) with 0 <= ji <= Ci.",
              "Initial State: (0, ..., 0) or custom initial volumes (e.g., (8, 0, 0)).",
              "Goal Test: Any jug holds exact target volume (target in state).",
              "Branching Factor: b <= 2k + k(k - 1) (<=6 for 2 jugs; <=12 for 3 jugs)."],
             badge="AGENT MODEL", font_size=12)

    add_card(s3, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Water-Conservation Non-Uniform Cost Model",
             ["1. Fill jug i (ji < Ci):",
              "   Cost = Ci - ji  (fresh liters drawn from tap, >= 1).",
              "2. Empty jug i (ji > 0):",
              "   Cost = ji  (water wasted down the drain, >= 1).",
              "3. Pour jug i -> jug j (ji > 0, jj < Cj):",
              "   Cost = 1  (cheap transfer reusing existing water!).",
              "",
              "Why Non-Uniform Costs Matter:",
              "  On (3, 11) -> 7: BFS finds 12 steps (cost 40), while UCS/A* find 14 steps costing only 36!",
              "  On (8, 5, 3) from (8,0,0) -> 4: BFS costs 12 vs UCS/A* pure-pour cost 6!"],
             badge="FAIR ALGORITHM COMPARISON", font_size=11.5)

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
              "Instantly rejects impossible targets before expanding a single node."],
             badge="ZERO-COST PRUNING")

    add_card(s4, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Practical Examples",
             ["Example 1 (2-Jug Solvable):",
              "  Caps = (3, 11), Init = (0, 0), Target = 7",
              "  gcd(3, 11) = 1 -> 7 % 1 == 0 and 7 <= 11 -> SOLVABLE (UCS cost 36).",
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
    # SLIDE 5: Search Algorithms Spectrum (9 Algorithms)
    # ══════════════════════════════════════════════════════════════════
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_background(s5)
    add_header(s5, "Pillar 1: Complete Spectrum of 9 Implemented Search Algorithms")

    rows, cols = 10, 5
    left, top, width, height = Inches(0.65), Inches(1.65), Inches(12.0), Inches(5.3)
    table_shape = s5.shapes.add_table(rows, cols, left, top, width, height)
    table = table_shape.table

    headers = ["Algorithm", "Category", "Priority / Strategy", "Space", "Optimality Guarantee"]
    col_widths = [Inches(2.5), Inches(1.5), Inches(3.2), Inches(1.8), Inches(3.0)]
    for i, w in enumerate(col_widths):
        table.columns[i].width = w

    for i, h in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = CARD_BG
        p = cell.text_frame.paragraphs[0]
        p.font.bold = True
        p.font.size = Pt(12)
        p.font.color.rgb = ACCENT_CYAN

    data = [
        ["BFS", "Uninformed", "FIFO Queue (min steps)", "O(b^d)", "Optimal steps (not water cost)"],
        ["UCS (Dijkstra)", "Uninformed", "Min-Heap: g(n) + best_g", "O(b^(C*/e))", "Optimal cost (cost <= BFS)"],
        ["A* (Admissible h)", "Informed", "Min-Heap: g(n) + h_adm(n)", "O(b^d)", "Optimal cost (== UCS <= BFS)"],
        ["Weighted A* (w=2.5)", "Informed", "Min-Heap: g(n) + 2.5*h_adm(n)", "O(b^d)", "Bounded: cost <= 2.5 * opt"],
        ["A* + MLP Neural h", "Informed (ML)", "Min-Heap: g(n) + h_MLP(n)", "O(b^d)", "Near-optimal (8/9 optimal!)"],
        ["Greedy + MLP h", "Informed (ML)", "Min-Heap: h_MLP(n) only", "O(b^m)", "No (fewest nodes, higher cost)"],
        ["Bidirectional BFS", "Uninformed", "Fwd succ() + Bwd pred()", "O(b^(d/2))", "Optimal steps (valid paths)"],
        ["IDA* (Admissible h)", "Memory-Bound", "DFS f-bound + in_path set", "O(d) linear", "Optimal cost (== UCS)"],
        ["DFS", "Uninformed", "LIFO Stack + parents set", "O(b*m)", "No (can wander, e.g. 52 steps)"]
    ]

    for row_idx, row_data in enumerate(data, start=1):
        for col_idx, text in enumerate(row_data):
            cell = table.cell(row_idx, col_idx)
            cell.text = text
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(20, 30, 48) if row_idx % 2 == 0 else CARD_BG
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(10.5)
            p.font.color.rgb = TEXT_LIGHT
            if col_idx == 0:
                p.font.bold = True
                p.font.color.rgb = ACCENT_GREEN if any(k in text for k in ("UCS", "A*", "Weighted")) else TEXT_LIGHT

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 6: Machine Learning Cost Heuristic (Pillar 2)
    # ══════════════════════════════════════════════════════════════════
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_background(s6)
    add_header(s6, "Pillar 2: Learning the Remaining Cost Heuristic with ML")

    add_card(s6, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "Ground Truth & Permutation-Invariant Features",
             ["Self-Supervised Labeling (Backwards Multi-Source Dijkstra):",
              "  Builds full weighted graph per config, reverses edges, and computes exact minimum remaining cost c*(n) from all goals.",
              "  Generated 145,500 cost-labeled states (2-jug up to 12L & 3-jug up to 9L).",
              "16 Canonicalized Features (sorted ascending & padded to MAX_JUGS=3):",
              "  • Sorting (cap, amt) pairs makes (8,5,3) == (3,5,8) — zero ordering shift!",
              "  • Capacities & Meta: cap1..3, target, n_jugs, gcd.",
              "  • Levels & Gaps: amt1..3, diff1..3 (|amt_i - target|).",
              "  • Summary: min_diff, total_water, n_full, n_empty."],
             badge="DATASET & FEATURES", font_size=11.5)

    add_card(s6, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Model Benchmark on Unseen Configs (GroupShuffleSplit)",
             ["Zero-Leakage Evaluation: 80/20 split grouped by config so test jug setups are 100% unseen.",
              "",
              "Linear Regression (Baseline):",
              "  • MAE = 2.543 cost units  |  R² = 0.419",
              "",
              "Random Forest Regressor (100 Trees):",
              "  • MAE = 1.493 cost units  |  R² = 0.600",
              "",
              "Multilayer Perceptron (MLP) — SELECTED:",
              "  • Pipeline: StandardScaler -> MLP(128 -> 64 -> 32 -> 1, ReLU, Adam).",
              "  • Performance: MAE = 1.184  |  R² = 0.742 (best on unseen configs!).",
              "  • Saved at models/mlp.joblib (~313 KB) with per-state caching."],
             badge="MODEL SELECTION", font_size=11.5)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 7: Provable Admissibility & Optimization (Pillar 3)
    # ══════════════════════════════════════════════════════════════════
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_background(s7)
    add_header(s7, "Pillar 3: Provable Admissibility, State Re-Opening & Adam")

    add_card(s7, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "3-Bound Provably Admissible Heuristic",
             ["For non-goal state s, h_adm(s) = max of 3 exact lower bounds:",
              "1. Water-Deficit Bound:",
              "   Every move satisfies cost >= max(0, delta sum(s)). So Fill cost >= max(0, target - sum(s)), plus +1 if target not in capacities.",
              "2. Exact 1-Step Lookahead:",
              "   If no immediate successor is a goal, >= 2 actions (cost >= 2) needed.",
              "3. 2-Jug Pure-Pour Closure:",
              "   If sum(s) >= target and pure Pours (<=3 states) miss target, must pay min Fill/Empty escape cost.",
              "Exhaustively verified 0 <= h_adm(s) <= c*(s) on EVERY reachable state!"],
             badge="GUARANTEED OPTIMAL A*", font_size=11.5)

    add_card(s7, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Gradient Descent & Runtime Optimizations",
             ["Adam Gradient Descent (MLP Training):",
              "  Minimizes MSE loss L(w) = (1/N) * sum(h_pred - c*)^2 on StandardScaler features with validation early stopping.",
              "",
              "Cheaper g-Cost State Re-Opening (best_g):",
              "  Skips stale heap items via (g_val > best_g[s]) while allowing strictly cheaper g-paths to re-open states cleanly.",
              "  Guarantees A* optimality even with inconsistent admissible heuristics.",
              "",
              "Active-Path Pruning & Caching:",
              "  O(d) in_path set in IDA* + per-state heuristic dict cache + startup warm-up."],
             badge="OPTIMIZATION & FAIRNESS", font_size=11.5)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 8: Experimental Benchmarks & 4-Panel Charts
    # ══════════════════════════════════════════════════════════════════
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_background(s8)
    add_header(s8, "Empirical Evaluation Across 10 Benchmark Configurations")

    if os.path.exists("charts.png"):
        s8.shapes.add_picture("charts.png", Inches(0.55), Inches(1.65), width=Inches(8.1))

    add_card(s8, Inches(8.8), Inches(1.65), Inches(3.95), Inches(5.3),
             "Key Benchmark Takeaways",
             ["BFS vs UCS Cost Gap:",
              "  (8,5,3)->4: BFS cost 12 vs UCS/A* cost 6 (50% cheaper!).",
              "  (16,11,6)->9: BFS cost 42 vs UCS/A* cost 23.",
              "  (3,11)->7: BFS 12 steps/cost 40 vs UCS/A* 14 steps/cost 36.",
              "",
              "A* & Weighted A* Pruning:",
              "  A* matches UCS cost on 9/9 cases with up to 61% fewer nodes (18 vs 46 on (8,5,3)).",
              "  WA*(2.5) cuts further (12->6 on (10,7,4); 74->65 on (16,11,6)).",
              "",
              "A* + MLP Neural Heuristic:",
              "  Optimal cost on 8/9 cases; only 2 nodes on (10,7,4) & 42 vs 113 UCS on (16,11,6) (-63%)!"],
             badge="EMPIRICAL PROOF", font_size=11)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 9: Interactive Web GUI & 9-Algorithm Comparator
    # ══════════════════════════════════════════════════════════════════
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_background(s9)
    add_header(s9, "Interactive Web GUI & Live 9-Algorithm Comparator")

    if os.path.exists("gui_screenshot.png"):
        s9.shapes.add_picture("gui_screenshot.png", Inches(0.75), Inches(1.75), height=Inches(5.0))

    add_card(s9, Inches(6.65), Inches(1.75), Inches(5.85), Inches(5.0),
             "Full-Stack Flask App & Interactive Features",
             ["REST API Endpoints (/solve & /compare):",
              "  • Supports all 9 algorithms + tunable Weighted A* multiplier (w).",
              "  • Displays Steps, Total Water Cost, Nodes Expanded, and Time (ms).",
              "",
              "Live Side-by-Side 9-Algorithm Table:",
              "  • Shows Optimal Cost & Min Steps badges, cost saved vs BFS, and % nodes pruned vs UCS.",
              "  • One-click 'Visualize' animates any compared algorithm immediately.",
              "",
              "Robust Replay, Reset & Validation:",
              "  • Per-step (+cost) pills, Reset Playback & Reset All controls, clean multi-replay timing, and request sequence guards."],
             badge="LIVE DEMO READY", font_size=11.5)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 10: Technical Challenges & Proposed Solutions (Rubric Core)
    # ══════════════════════════════════════════════════════════════════
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_background(s10)
    add_header(s10, "Technical Challenges & Proposed Engineering Solutions")

    add_card(s10, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "Challenges Encountered",
             ["1. Uniform Costs Masked Algorithm Differences:",
              "   Under cost=1, UCS collapsed to BFS and A* vs Weighted A* showed minimal separation.",
              "2. Closed-Set Re-Opening & Directed Reverse Edges:",
              "   A naive closed set dropped cheaper g-updates; naive Bidirectional BFS used forward successors() producing illegal moves.",
              "3. Jug-Ordering Distribution Shift in ML:",
              "   Training configs were ascending (3,5,8) while test puzzles were descending (8,5,3), degrading MLP accuracy.",
              "4. GUI Multi-Replay & Custom Initial State Solvability:",
              "   Replaying skipped the initial state; classic gcd(caps) rejected valid custom initial states."],
             badge="CHALLENGES", font_size=11.5)

    add_card(s10, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Implemented Solutions",
             ["1. Non-Uniform Water-Conservation Cost Model:",
              "   Fill=added L, Empty=dumped L, Pour=1 + provably admissible 3-bound heuristic verified on every reachable state.",
              "2. best_g State Re-Opening & Exact predecessors():",
              "   Skip stale heap items (g > best_g[s]) while re-opening cheaper paths; exact inverse transitions for Bidirectional BFS.",
              "3. Permutation-Invariant Features & Backwards Dijkstra:",
              "   Sorted (cap, amt) pairs in state_features() + 145,500 cost labels -> 8/9 optimal cost with A*+MLP.",
              "4. Clean Replay/Reset UX & Generalized GCD:",
              "   Added Reset controls, replay pause beat, reqSeq guard, and gcd(caps + initial) solvability."],
             badge="SOLUTIONS", font_size=11.5)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 11: Design Trade-offs & Automated Verification
    # ══════════════════════════════════════════════════════════════════
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_background(s11)
    add_header(s11, "Design Trade-offs & Automated Verification Suite")

    add_card(s11, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "Core Algorithmic Trade-offs",
             ["Steps vs. Water Cost (BFS vs. UCS/A*):",
              "  BFS minimizes move count (12 steps, cost 40 on (3,11)->7); UCS & A* conserve water (14 steps, cost 36).",
              "Admissibility vs. Search Speed:",
              "  A* (admissible) guarantees 100% optimal cost; Weighted A* (w=2.5) trades bounded cost (<=2.5x) for fewer nodes; A*+MLP prunes up to 63% vs UCS.",
              "RAM vs. Re-expansion (A* vs. IDA*):",
              "  A* uses O(b^d) memory to expand states once; IDA* uses O(d) stack memory with re-expansion overhead on cyclic graphs."],
             badge="AI INSIGHTS", font_size=11.5)

    add_card(s11, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Automated Verification (test_search.py)",
             ["Exhaustive Admissibility Test:",
              "  Verifies 0 <= h_adm(s) <= c*(s) on EVERY reachable state across all benchmark configs.",
              "Optimality & Re-Opening Proof:",
              "  Asserts cost(UCS) == cost(A*) <= cost(BFS), cost(WA*) <= w*cost(UCS), and tests a diamond graph with an inconsistent admissible heuristic.",
              "ML Invariance & API Reliability:",
              "  Verifies state_features((8,5,3)) == state_features((3,5,8)), legal moves on every step, and repeated Flask /solve + /compare runs with clean HTTP 400 validation."],
             badge="100% TESTS PASSING", font_size=11.5)

    # ══════════════════════════════════════════════════════════════════
    # SLIDE 12: Conclusion & Future Work
    # ══════════════════════════════════════════════════════════════════
    s12 = prs.slides.add_slide(blank_layout)
    set_slide_background(s12)
    add_header(s12, "Conclusion & Future Work")

    add_card(s12, Inches(0.8), Inches(1.75), Inches(5.6), Inches(4.9),
             "Conclusion",
             ["Delivered a complete, rigorously tested AI Water Jug system integrating Searching (9 algorithms), Learning (MLP cost heuristic), and Optimization (Bézout/GCD, Adam, best_g pruning).",
              "Non-uniform water costs create meaningful, verified separation across BFS, UCS, A*, Weighted A*, and A*+MLP.",
              "Every guarantee (admissibility, optimality, re-opening, permutation invariance, GUI multi-run stability) is verified by test_search.py.",
              "Interactive Flask GUI + Live 9-Algorithm Comparator brings AI trade-offs to life."],
             badge="SUMMARY", font_size=12)

    add_card(s12, Inches(6.9), Inches(1.75), Inches(5.6), Inches(4.9),
             "Future Enhancements",
             ["Asymmetric Lower-Bound Neural Loss:",
              "  Penalize overestimation more strongly during MLP training to push the learned heuristic toward near-strict admissibility.",
              "",
              "Anytime Weighted A* (ARA*):",
              "  Start with high weight w for an instant solution, then iteratively lower w -> 1.0 reusing search results until optimal.",
              "",
              "k-Jug Scaling with DeepSets / GNNs:",
              "  Replace zero-padded fixed vectors with permutation-invariant set networks supporting arbitrary numbers of jugs."],
             badge="NEXT STEPS", font_size=12)

    output_path = "presentation.pptx"
    prs.save(output_path)
    print(f"Presentation saved successfully to {os.path.abspath(output_path)}")


if __name__ == "__main__":
    create_deck()

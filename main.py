import gradio as gr
import time
from grid import create_grid
from utils import get_path, draw
from algorithms import bfs, dfs, dijkstra, astar, greedy, bidirectional_bfs
import matplotlib.pyplot as plt
import numpy as np

ALGOS = {
    "BFS": bfs,
    "DFS": dfs,
    "Dijkstra": dijkstra,
    "A*": astar,
    "Greedy": greedy,
    "Bidirectional BFS": bidirectional_bfs,
}

ALGO_DESCRIPTIONS = {
    "BFS": "Explores level-by-level. Guarantees shortest path on unweighted graphs.",
    "DFS": "Explores deeply first. Fast but does NOT guarantee shortest path.",
    "Dijkstra": "Weighted shortest path. Optimal but slower on large grids.",
    "A*": "Heuristic-guided search. Fastest optimal algorithm here.",
    "Greedy": "Rushes toward goal. Very fast but suboptimal.",
    "Bidirectional BFS": "Searches from both ends simultaneously. Great efficiency.",
}

# ── Store metrics for comparison chart ──────────────
algo_metrics = {algo: {"times": [], "efficiency": [], "path_lengths": []} for algo in ALGOS}

def generate_performance_chart():
    """Generate a beautiful performance comparison chart"""
    fig, axes = plt.subplots(1, 3, figsize=(15, 4), facecolor='#060912')
    fig.patch.set_alpha(1.0)
    
    algos_with_data = [a for a in ALGOS.keys() if algo_metrics[a]["times"]]
    
    if not algos_with_data:
        return fig
    
    colors = ['#a78bfa', '#60a5fa', '#34d399', '#fbbf24', '#f87171', '#ec4899']
    color_map = {algo: colors[i % len(colors)] for i, algo in enumerate(ALGOS.keys())}
    
    # ── Chart 1: Execution Time ────────────────────────
    ax1 = axes[0]
    avg_times = [np.mean(algo_metrics[a]["times"]) for a in algos_with_data]
    bars1 = ax1.bar(algos_with_data, avg_times, color=[color_map[a] for a in algos_with_data], alpha=0.8, edgecolor='#1e2535', linewidth=1.5)
    ax1.set_ylabel('Time (seconds)', color='#94a3b8', fontfamily='monospace', fontsize=9, fontweight=600)
    ax1.set_title('Execution Time', color='#e2e8f8', fontfamily='Syne', fontsize=12, fontweight=700, pad=15)
    ax1.set_facecolor('#0d1117')
    ax1.grid(axis='y', alpha=0.15, linestyle='--', color='#1e2535')
    ax1.tick_params(colors='#64748b', labelsize=8)
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right', fontsize=8, color='#94a3b8')
    
    # ── Chart 2: Search Efficiency ─────────────────────
    ax2 = axes[1]
    avg_efficiency = [np.mean(algo_metrics[a]["efficiency"]) for a in algos_with_data]
    bars2 = ax2.bar(algos_with_data, avg_efficiency, color=[color_map[a] for a in algos_with_data], alpha=0.8, edgecolor='#1e2535', linewidth=1.5)
    ax2.set_ylabel('Efficiency (%)', color='#94a3b8', fontfamily='monospace', fontsize=9, fontweight=600)
    ax2.set_title('Search Coverage', color='#e2e8f8', fontfamily='Syne', fontsize=12, fontweight=700, pad=15)
    ax2.set_facecolor('#0d1117')
    ax2.grid(axis='y', alpha=0.15, linestyle='--', color='#1e2535')
    ax2.tick_params(colors='#64748b', labelsize=8)
    plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right', fontsize=8, color='#94a3b8')
    ax2.set_ylim([0, 105])
    
    # ── Chart 3: Path Length ────────────────────────────
    ax3 = axes[2]
    avg_path = [np.mean(algo_metrics[a]["path_lengths"]) if algo_metrics[a]["path_lengths"] else 0 for a in algos_with_data]
    bars3 = ax3.bar(algos_with_data, avg_path, color=[color_map[a] for a in algos_with_data], alpha=0.8, edgecolor='#1e2535', linewidth=1.5)
    ax3.set_ylabel('Path Length (steps)', color='#94a3b8', fontfamily='monospace', fontsize=9, fontweight=600)
    ax3.set_title('Solution Quality', color='#e2e8f8', fontfamily='Syne', fontsize=12, fontweight=700, pad=15)
    ax3.set_facecolor('#0d1117')
    ax3.grid(axis='y', alpha=0.15, linestyle='--', color='#1e2535')
    ax3.tick_params(colors='#64748b', labelsize=8)
    plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right', fontsize=8, color='#94a3b8')
    
    plt.tight_layout()
    return fig

def run(algo, grid_size, density):
    grid_size = int(grid_size)
    grid = create_grid(grid_size, density / 100.0)
    start, end = (0, 0), (grid_size - 1, grid_size - 1)

    func = ALGOS.get(algo, bfs)
    t1 = time.perf_counter()
    parent, visited = func(grid, start, end)
    t2 = time.perf_counter()

    path = get_path(parent, start, end)
    img = draw(grid, visited, path, start, end)

    elapsed = round(t2 - t1, 5)
    total_cells = grid_size * grid_size
    efficiency = round((len(visited) / total_cells) * 100, 1) if total_cells > 0 else 0
    found = len(path) > 0

    # ── Store metrics ────────────────────────────────────
    algo_metrics[algo]["times"].append(elapsed)
    algo_metrics[algo]["efficiency"].append(efficiency)
    algo_metrics[algo]["path_lengths"].append(len(path) if found else 0)

    optimality = {
        "BFS": "✅ Optimal",
        "DFS": "⚠️ Suboptimal",
        "Dijkstra": "✅ Optimal",
        "A*": "✅ Optimal",
        "Greedy": "⚠️ Suboptimal",
        "Bidirectional BFS": "✅ Optimal",
    }.get(algo, "—")

    status = "✅ Path Found" if found else "❌ No Path Exists"

    result_md = f"""
<div class="result-card">
  <div class="result-row"><span class="lbl">Status</span><span class="val">{status}</span></div>
  <div class="result-row"><span class="lbl">Path Length</span><span class="val">{len(path)} steps</span></div>
  <div class="result-row"><span class="lbl">Nodes Visited</span><span class="val">{len(visited)} / {total_cells}</span></div>
  <div class="result-row"><span class="lbl">Search Coverage</span><span class="val">{efficiency}%</span></div>
  <div class="result-row"><span class="lbl">Execution Time</span><span class="val">{elapsed}s</span></div>
  <div class="result-row"><span class="lbl">Optimality</span><span class="val">{optimality}</span></div>
</div>
"""
    
    chart = generate_performance_chart()
    
    return img, result_md, chart


CSS = """
/* ── Fonts ─────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Base ───────────────────────────────────────────── */
*, *::before, *::after { box-sizing: border-box; }

body, .gradio-container {
    background: #060912 !important;
    color: #e2e8f8 !important;
    font-family: 'Syne', sans-serif !important;
}

/* ── Header ─────────────────────────────────────────── */
.app-header {
    text-align: center;
    padding: 36px 0 20px;
    position: relative;
}
.app-header h1 {
    font-size: 2.6rem;
    font-weight: 800;
    letter-spacing: -0.5px;
    background: linear-gradient(130deg, #a78bfa, #60a5fa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
}
.app-header p {
    color: #64748b;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
    margin: 6px 0 0;
    letter-spacing: 0.04em;
}

/* ── Panel ──────────────────────────────────────────── */
.panel {
    background: #0d1117;
    border: 1px solid #1e2535;
    border-radius: 14px;
    padding: 24px;
}
.panel-title {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #475569;
    margin-bottom: 16px;
    font-family: 'JetBrains Mono', monospace;
}

/* ── Gradio input overrides ─────────────────────────── */
label span { color: #94a3b8 !important; font-family: 'JetBrains Mono', monospace !important; font-size: 0.78rem !important; }

select, .gr-dropdown {
    background: #111827 !important;
    border: 1px solid #1e2d45 !important;
    color: #e2e8f8 !important;
    border-radius: 8px !important;
    font-family: 'Syne', sans-serif !important;
}
input[type=range] { accent-color: #7c3aed; }

/* ── Run button ─────────────────────────────────────── */
#run-btn {
    background: linear-gradient(135deg, #7c3aed, #2563eb) !important;
    border: none !important;
    color: #fff !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1rem !important;
    letter-spacing: 0.04em !important;
    border-radius: 10px !important;
    padding: 14px 0 !important;
    width: 100% !important;
    cursor: pointer !important;
    transition: opacity 0.2s, transform 0.15s !important;
    box-shadow: 0 0 24px #7c3aed55 !important;
}
#run-btn:hover { opacity: 0.9 !important; transform: translateY(-1px) !important; }

/* ── Algo description ───────────────────────────────── */
#algo-desc {
    background: #0a0f1c;
    border: 1px solid #1e2535;
    border-left: 3px solid #7c3aed;
    border-radius: 8px;
    padding: 10px 14px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
    color: #94a3b8;
    min-height: 42px;
    line-height: 1.5;
}

/* ── Legend ─────────────────────────────────────────── */
.legend {
    display: flex;
    gap: 18px;
    flex-wrap: wrap;
    margin-top: 10px;
}
.legend-item {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 0.75rem;
    color: #64748b;
    font-family: 'JetBrains Mono', monospace;
}
.legend-dot {
    width: 12px; height: 12px;
    border-radius: 3px;
    flex-shrink: 0;
}

/* ── Result card ────────────────────────────────────── */
.result-card {
    background: #0d1117;
    border: 1px solid #1e2535;
    border-radius: 12px;
    padding: 16px 20px;
    font-family: 'JetBrains Mono', monospace;
}
.result-row {
    display: flex;
    justify-content: space-between;
    padding: 8px 0;
    border-bottom: 1px solid #1e2535;
    font-size: 0.82rem;
}
.result-row:last-child { border-bottom: none; }
.lbl { color: #475569; }
.val { color: #e2e8f8; font-weight: 500; }

/* ── Image output ───────────────────────────────────── */
.gr-image img {
    border-radius: 12px !important;
    border: 1px solid #1e2535 !important;
}

/* ── Footer ─────────────────────────────────────────── */
.app-footer {
    text-align: center;
    padding: 20px 0 32px;
    color: #1e2535;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.06em;
}
"""

ALGO_LIST = list(ALGOS.keys())

def update_desc(algo):
    return ALGO_DESCRIPTIONS.get(algo, "")

with gr.Blocks(css=CSS, theme=gr.themes.Base()) as demo:

    # ── Header ──────────────────────────────────────────
    gr.HTML("""
    <div class="app-header">
        <h1>⬡ Pathfinding Visualizer</h1>
        <p>SEARCH ALGORITHM ANALYSIS · FYP PROJECT</p>
    </div>
    """)

    with gr.Row(equal_height=False):

        # ── LEFT: Controls ───────────────────────────────
        with gr.Column(scale=1, min_width=280):
            gr.HTML('<div class="panel-title">Algorithm</div>')

            algo_dd = gr.Dropdown(
                choices=ALGO_LIST,
                value="A*",
                label="Select Algorithm",
                container=True,
            )

            algo_desc = gr.HTML(
                value=f'<div class="algo-desc">{ALGO_DESCRIPTIONS["A*"]}</div>'
            )

            gr.HTML('<div class="panel-title" style="margin-top:20px">Grid Settings</div>')

            grid_size_sl = gr.Slider(
                minimum=10, maximum=50, value=20, step=1,
                label="Grid Size (N×N)",
            )
            density_sl = gr.Slider(
                minimum=0, maximum=45, value=20, step=1,
                label="Obstacle Density (%)",
            )

            run_btn = gr.Button("▶  Run Visualization", elem_id="run-btn")

            gr.HTML("""
            <div style="margin-top:20px">
                <div class="panel-title">Legend</div>
                <div class="legend">
                    <div class="legend-item"><div class="legend-dot" style="background:#ef4444"></div>Start / End</div>
                    <div class="legend-item"><div class="legend-dot" style="background:#22c55e"></div>Path</div>
                    <div class="legend-item"><div class="legend-dot" style="background:#3b82f6"></div>Visited</div>
                    <div class="legend-item"><div class="legend-dot" style="background:#1e293b;border:1px solid #334155"></div>Obstacle</div>
                </div>
            </div>
            """)

        # ── RIGHT: Output ────────────────────────────────
        with gr.Column(scale=2):
            gr.HTML('<div class="panel-title">Visualization</div>')
            img_out = gr.Image(label="", show_label=False, height=420)

            gr.HTML('<div class="panel-title" style="margin-top:18px">Results</div>')
            results_md = gr.HTML(value='<div class="result-card" style="color:#475569;font-family:JetBrains Mono,monospace;font-size:0.8rem;padding:16px">Run an algorithm to see results...</div>')

    # ── BOTTOM: Performance Chart ───────────────────────
    gr.HTML('<div class="panel-title" style="margin: 28px 0 12px 24px;">Performance Comparison</div>')
    chart_out = gr.Plot(label="Algorithm Performance Metrics", show_label=False)

    gr.HTML('<div class="app-footer">AI PATHFINDING VISUALIZER · FYP · BUILT WITH GRADIO + PYTHON</div>')

    # ── Event wiring ─────────────────────────────────────
    algo_dd.change(
        fn=lambda a: f'<div class="algo-desc" style="background:#0a0f1c;border:1px solid #1e2535;border-left:3px solid #7c3aed;border-radius:8px;padding:10px 14px;font-family:JetBrains Mono,monospace;font-size:0.76rem;color:#94a3b8;line-height:1.5">{ALGO_DESCRIPTIONS.get(a,"")}</div>',
        inputs=algo_dd,
        outputs=algo_desc,
    )

    run_btn.click(
        fn=run,
        inputs=[algo_dd, grid_size_sl, density_sl],
        outputs=[img_out, results_md, chart_out],
    )

if __name__ == "__main__":
    demo.launch(share=True, server_name="0.0.0.0", server_port=7860)

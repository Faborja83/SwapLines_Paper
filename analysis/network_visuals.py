"""
network_visuals.py
==================

Builds two communication assets for the swap-lines paper:

1. A publication-style static figure with three network snapshots.
2. A GitHub-friendly interactive HTML animation with a time slider.

Outputs:
  analysis/network_visuals/paper_network_snapshots.png
  analysis/network_visuals/paper_network_snapshots.pdf
  analysis/network_visuals/github_network_animation.html
  analysis/network_visuals/network_animation_data.json
  analysis/network_visuals/network_visual_report.txt
"""

from __future__ import annotations

import json
import math
import os
from datetime import datetime, date

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)
OUT_DIR = os.path.join(SCRIPT_DIR, "network_visuals")

LINES_FILE = (
    r"C:\Users\Faborja\Downloads\Datasets\Dataset on the Global Network of Liquidity Lines"
    r"\web-lines-main\web-lines-main\liquidity_lines_0126.csv"
)
PANEL_FILE = os.path.join(SCRIPT_DIR, "panel_master.csv")

STATIC_DATES = ["2008-10", "2011-12", "2020-04"]
HTML_DATE_START = "2000-01"
HTML_DATE_END = "2025-12"

LABEL_ISOS = {
    "USA", "CAN", "MEX", "GBR", "CHE", "EA", "JPN", "KOR", "SGP",
    "HKG", "AUS", "NZL", "BRA", "IDN", "CHN"
}

STATUS_COLORS = {
    "direct": "#c94f3d",
    "indirect": "#f4a261",
    "connected": "#4c78a8",
    "disconnected": "#c9d1d9",
}

EDGE_COLOR = "#aab4be"
USA_COLOR = "#1b263b"


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def parse_mdY(value: str) -> date | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        month, day, year = [int(part) for part in value.strip().split("/")]
        if year >= 9999:
            year = 2100
        return date(year, month, day)
    except Exception:
        return None


def ym_to_date(ym_str: str) -> date:
    return datetime.strptime(ym_str + "-01", "%Y-%m-%d").date()


def date_to_label(d: str) -> str:
    return datetime.strptime(d + "-01", "%Y-%m-%d").strftime("%b %Y")


def month_range(start_ym: str, end_ym: str) -> list[str]:
    months = []
    current = datetime.strptime(start_ym + "-01", "%Y-%m-%d")
    end = datetime.strptime(end_ym + "-01", "%Y-%m-%d")
    while current <= end:
        months.append(current.strftime("%Y-%m"))
        if current.month == 12:
            current = current.replace(year=current.year + 1, month=1)
        else:
            current = current.replace(month=current.month + 1)
    return months


def classify_status(dist_value: float | None) -> str:
    if dist_value is None or pd.isna(dist_value):
        return "disconnected"
    if dist_value == 1:
        return "direct"
    if dist_value == 2:
        return "indirect"
    if dist_value >= 3:
        return "connected"
    return "disconnected"


def load_panel() -> pd.DataFrame:
    df = pd.read_csv(
        PANEL_FILE,
        usecols=[
            "iso3", "date", "dist_USA", "incloseness", "reachable_nodes",
            "beta_12m", "treated_now"
        ],
    )
    df["dist_USA"] = pd.to_numeric(df["dist_USA"], errors="coerce")
    df["incloseness"] = pd.to_numeric(df["incloseness"], errors="coerce").fillna(0.0)
    df["reachable_nodes"] = pd.to_numeric(df["reachable_nodes"], errors="coerce").fillna(0.0)
    df["beta_12m"] = pd.to_numeric(df["beta_12m"], errors="coerce")
    return df


def load_lines() -> pd.DataFrame:
    df = pd.read_csv(LINES_FILE)
    df["start_dt"] = df["start_date"].map(parse_mdY)
    df["end_dt"] = df["end_date"].map(parse_mdY)
    usd_mask = (
        df["currency_of_deal"].astype(str).str.contains("USD", na=False)
        | (df["source_currency"].astype(str) == "USD")
    )
    bilateral_mask = df["deal_type"].astype(str).str.lower() != "pooled fund"
    df = df.loc[usd_mask & bilateral_mask].copy()
    return df


def active_edges(lines_df: pd.DataFrame, ym_str: str) -> list[tuple[str, str]]:
    dt = ym_to_date(ym_str)
    active = lines_df.loc[
        (lines_df["start_dt"].notna())
        & (lines_df["start_dt"] <= dt)
        & (lines_df["end_dt"].notna())
        & (lines_df["end_dt"] >= dt)
    ].copy()

    edges = set()
    for _, row in active.iterrows():
        src = str(row["ISO_source"]).strip()
        dst = str(row["ISO_recipient"]).strip()
        if not src or not dst or src == "nan" or dst == "nan" or src == dst:
            continue
        edge = tuple(sorted((src, dst)))
        edges.add(edge)
    return sorted(edges)


def build_layout(all_nodes: list[str], union_edges: list[tuple[str, str]]) -> dict[str, tuple[float, float]]:
    graph = nx.Graph()
    graph.add_nodes_from(all_nodes)
    graph.add_edges_from(union_edges)

    non_isolates = [node for node in graph.nodes if graph.degree(node) > 0]
    isolates = [node for node in graph.nodes if graph.degree(node) == 0]

    pos = {}
    if non_isolates:
        subgraph = graph.subgraph(non_isolates).copy()
        center_guess = {"USA": (0.0, 0.0)} if "USA" in subgraph.nodes else None
        pos_non = nx.spring_layout(
            subgraph,
            seed=42,
            k=0.45,
            iterations=300,
            pos=center_guess,
            fixed=["USA"] if "USA" in subgraph.nodes else None,
        )
        pos.update({node: (float(x), float(y)) for node, (x, y) in pos_non.items()})

    if isolates:
        radius = 1.55
        for idx, node in enumerate(sorted(isolates)):
            angle = 2.0 * math.pi * idx / max(len(isolates), 1)
            pos[node] = (radius * math.cos(angle), radius * math.sin(angle))

    if "USA" in pos:
        pos["USA"] = (0.0, 0.0)

    xs = [xy[0] for xy in pos.values()]
    ys = [xy[1] for xy in pos.values()]
    max_abs = max(max(abs(x) for x in xs), max(abs(y) for y in ys), 1.0)
    scale = 1.0 / max_abs
    pos = {node: (x * scale, y * scale) for node, (x, y) in pos.items()}

    return pos


def node_snapshot(panel_df: pd.DataFrame, ym_str: str, all_nodes: list[str]) -> list[dict]:
    sub = panel_df.loc[panel_df["date"] == ym_str].copy()
    lookup = sub.set_index("iso3").to_dict(orient="index")

    nodes = []
    closeness_values = [lookup.get(iso, {}).get("incloseness", 0.0) for iso in all_nodes]
    max_close = max(closeness_values) if closeness_values else 1.0
    max_close = max(max_close, 1e-9)

    for iso in all_nodes:
        row = lookup.get(iso, {})
        dist = row.get("dist_USA")
        close = float(row.get("incloseness", 0.0) or 0.0)
        reachable = float(row.get("reachable_nodes", 0.0) or 0.0)
        beta = row.get("beta_12m")
        status = classify_status(dist)
        size = 35.0 + 185.0 * math.sqrt(max(close, 0.0) / max_close)
        if iso == "USA":
            size = max(size, 260.0)
            status = "direct"
        nodes.append(
            {
                "iso": iso,
                "status": status,
                "dist_USA": None if pd.isna(dist) else float(dist),
                "incloseness": close,
                "reachable_nodes": reachable,
                "beta_12m": None if pd.isna(beta) else float(beta),
                "size": size,
            }
        )
    return nodes


def draw_snapshot(ax, title: str, nodes: list[dict], edges: list[tuple[str, str]], pos: dict[str, tuple[float, float]]):
    ax.set_title(title, fontsize=12, weight="bold")
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.15, 1.15)
    ax.axis("off")

    active_nodes = {node["iso"] for node in nodes if node["status"] != "disconnected"}

    for src, dst in edges:
        x1, y1 = pos[src]
        x2, y2 = pos[dst]
        alpha = 0.45 if src in active_nodes and dst in active_nodes else 0.15
        ax.plot([x1, x2], [y1, y2], color=EDGE_COLOR, lw=0.8, alpha=alpha, zorder=1)

    for status in ["disconnected", "connected", "indirect", "direct"]:
        subset = [node for node in nodes if node["status"] == status and node["iso"] != "USA"]
        if not subset:
            continue
        xs = [pos[node["iso"]][0] for node in subset]
        ys = [pos[node["iso"]][1] for node in subset]
        sizes = [node["size"] for node in subset]
        ax.scatter(
            xs,
            ys,
            s=sizes,
            c=STATUS_COLORS[status],
            edgecolors="white",
            linewidths=0.5,
            alpha=0.92 if status != "disconnected" else 0.75,
            zorder=2,
        )

    if "USA" in pos:
        ax.scatter(
            [pos["USA"][0]],
            [pos["USA"][1]],
            s=320,
            c=USA_COLOR,
            edgecolors="white",
            linewidths=0.9,
            zorder=3,
        )
        ax.text(pos["USA"][0], pos["USA"][1] + 0.05, "USA", fontsize=8, ha="center", color=USA_COLOR)

    for node in nodes:
        iso = node["iso"]
        if iso == "USA" or iso in LABEL_ISOS:
            x, y = pos[iso]
            ax.text(x, y + 0.032, iso, fontsize=7, ha="center", va="bottom", color="#243447", zorder=4)

    counts = {
        "direct": sum(node["status"] == "direct" for node in nodes),
        "indirect": sum(node["status"] == "indirect" for node in nodes),
        "connected": sum(node["status"] == "connected" for node in nodes),
    }
    subtitle = (
        f"Direct: {counts['direct']}   "
        f"Indirect: {counts['indirect']}   "
        f"Further connected: {counts['connected']}   "
        f"Edges: {len(edges)}"
    )
    ax.text(0.0, -1.11, subtitle, fontsize=8, ha="center", color="#44515c")


def build_static_figure(panel_df: pd.DataFrame, lines_df: pd.DataFrame):
    all_nodes = sorted(panel_df["iso3"].dropna().unique().tolist())
    union_edges = set()
    snapshots = []
    for ym in STATIC_DATES:
        edges = active_edges(lines_df, ym)
        union_edges.update(edges)
        snapshots.append((ym, edges, node_snapshot(panel_df, ym, all_nodes)))

    pos = build_layout(all_nodes, sorted(union_edges))

    fig, axes = plt.subplots(1, 3, figsize=(16, 5.6), constrained_layout=True)
    for ax, (ym, edges, nodes) in zip(axes, snapshots):
        draw_snapshot(ax, date_to_label(ym), nodes, edges, pos)

    legend_items = [
        Patch(facecolor=STATUS_COLORS["direct"], edgecolor="none", label="Direct link to the Fed"),
        Patch(facecolor=STATUS_COLORS["indirect"], edgecolor="none", label="Two steps from the Fed"),
        Patch(facecolor=STATUS_COLORS["connected"], edgecolor="none", label="Further connected"),
        Patch(facecolor=STATUS_COLORS["disconnected"], edgecolor="none", label="Disconnected"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=USA_COLOR, markersize=9, label="Federal Reserve"),
    ]
    fig.legend(
        handles=legend_items,
        loc="lower center",
        ncol=5,
        frameon=False,
        bbox_to_anchor=(0.5, -0.02),
        fontsize=9,
    )
    fig.suptitle(
        "USD Swap-Line Network Around Key Episodes",
        fontsize=15,
        weight="bold",
        y=1.02,
    )

    png_path = os.path.join(OUT_DIR, "paper_network_snapshots.png")
    pdf_path = os.path.join(OUT_DIR, "paper_network_snapshots.pdf")
    fig.savefig(png_path, dpi=300, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)

    return pos, png_path, pdf_path


def build_animation_payload(panel_df: pd.DataFrame, lines_df: pd.DataFrame, pos: dict[str, tuple[float, float]]):
    all_nodes = sorted(panel_df["iso3"].dropna().unique().tolist())
    months = month_range(HTML_DATE_START, HTML_DATE_END)

    frames = []
    for ym in months:
        edges = active_edges(lines_df, ym)
        nodes = node_snapshot(panel_df, ym, all_nodes)
        direct = sum(node["status"] == "direct" for node in nodes)
        indirect = sum(node["status"] == "indirect" for node in nodes)
        connected = sum(node["status"] == "connected" for node in nodes)
        frames.append(
            {
                "date": ym,
                "label": date_to_label(ym),
                "edges": edges,
                "nodes": nodes,
                "summary": {
                    "direct": direct,
                    "indirect": indirect,
                    "connected": connected,
                    "edges": len(edges),
                },
            }
        )

    payload = {
        "positions": {iso: {"x": pos[iso][0], "y": pos[iso][1]} for iso in all_nodes},
        "frames": frames,
        "colors": STATUS_COLORS | {"usa": USA_COLOR, "edge": EDGE_COLOR},
    }
    return payload


def write_html(payload: dict):
    json_path = os.path.join(OUT_DIR, "network_animation_data.json")
    html_path = os.path.join(OUT_DIR, "github_network_animation.html")

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>USD Swap-Line Network Animation</title>
  <style>
    :root {{
      --ink: #1f2933;
      --muted: #52606d;
      --bg: #f7f9fb;
      --panel: #ffffff;
      --line: #d9e2ec;
    }}
    body {{
      margin: 0;
      font-family: Georgia, "Times New Roman", serif;
      background: linear-gradient(180deg, #f8fbfd 0%, #eef4f8 100%);
      color: var(--ink);
    }}
    .wrap {{
      max-width: 1180px;
      margin: 0 auto;
      padding: 28px 20px 36px;
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: 30px;
      line-height: 1.15;
    }}
    .deck {{
      color: var(--muted);
      max-width: 850px;
      font-size: 17px;
      line-height: 1.45;
      margin-bottom: 18px;
    }}
    .controls {{
      display: flex;
      gap: 14px;
      flex-wrap: wrap;
      align-items: center;
      background: rgba(255,255,255,0.86);
      border: 1px solid var(--line);
      border-radius: 14px;
      padding: 12px 14px;
      margin-bottom: 16px;
      box-shadow: 0 10px 24px rgba(15, 23, 42, 0.05);
    }}
    button {{
      border: 0;
      background: #17324d;
      color: white;
      border-radius: 999px;
      padding: 10px 16px;
      cursor: pointer;
      font-size: 14px;
    }}
    input[type=range] {{
      flex: 1 1 360px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) 280px;
      gap: 18px;
    }}
    .panel {{
      background: rgba(255,255,255,0.88);
      border: 1px solid var(--line);
      border-radius: 18px;
      box-shadow: 0 12px 30px rgba(15, 23, 42, 0.07);
      overflow: hidden;
    }}
    #viz {{
      width: 100%;
      height: 760px;
      display: block;
      background: radial-gradient(circle at 50% 40%, #ffffff 0%, #f4f8fb 62%, #edf3f7 100%);
    }}
    .side {{
      padding: 18px 18px 14px;
    }}
    .kicker {{
      text-transform: uppercase;
      letter-spacing: 0.08em;
      font-size: 11px;
      color: #7b8794;
      margin-bottom: 8px;
    }}
    .date {{
      font-size: 28px;
      margin: 0 0 14px;
    }}
    .stat {{
      display: flex;
      justify-content: space-between;
      border-top: 1px solid var(--line);
      padding: 10px 0;
      font-size: 15px;
    }}
    .legend {{
      margin-top: 16px;
      border-top: 1px solid var(--line);
      padding-top: 14px;
    }}
    .legend-row {{
      display: flex;
      align-items: center;
      gap: 10px;
      margin: 8px 0;
      color: var(--muted);
      font-size: 14px;
    }}
    .swatch {{
      width: 12px;
      height: 12px;
      border-radius: 50%;
      border: 1px solid rgba(0,0,0,0.08);
    }}
    .foot {{
      color: var(--muted);
      font-size: 13px;
      line-height: 1.45;
      margin-top: 16px;
    }}
    @media (max-width: 980px) {{
      .grid {{
        grid-template-columns: 1fr;
      }}
      #viz {{
        height: 620px;
      }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>USD Swap-Line Network, 2000-2025</h1>
    <div class="deck">
      A time-varying view of the bilateral USD swap-line network used in the paper. Node color shows each country's
      distance from the Federal Reserve in the network snapshot for that month, and node size scales with in-closeness.
    </div>
    <div class="controls panel">
      <button id="playBtn">Play</button>
      <input id="slider" type="range" min="0" max="{len(payload['frames']) - 1}" value="0" step="1">
      <div id="sliderLabel" style="font-size:14px;color:#52606d;"></div>
    </div>
    <div class="grid">
      <div class="panel">
        <svg id="viz" viewBox="0 0 920 760"></svg>
      </div>
      <div class="panel side">
        <div class="kicker">Snapshot</div>
        <h2 id="dateLabel" class="date"></h2>
        <div class="stat"><span>Direct links to Fed</span><strong id="statDirect"></strong></div>
        <div class="stat"><span>Two steps away</span><strong id="statIndirect"></strong></div>
        <div class="stat"><span>Further connected</span><strong id="statConnected"></strong></div>
        <div class="stat"><span>Active USD edges</span><strong id="statEdges"></strong></div>
        <div class="legend">
          <div class="legend-row"><span class="swatch" style="background:{STATUS_COLORS['direct']};"></span>Direct link to the Fed</div>
          <div class="legend-row"><span class="swatch" style="background:{STATUS_COLORS['indirect']};"></span>Two steps from the Fed</div>
          <div class="legend-row"><span class="swatch" style="background:{STATUS_COLORS['connected']};"></span>Further connected to the network</div>
          <div class="legend-row"><span class="swatch" style="background:{STATUS_COLORS['disconnected']};"></span>Disconnected</div>
          <div class="legend-row"><span class="swatch" style="background:{USA_COLOR};"></span>Federal Reserve node</div>
        </div>
        <div class="foot">
          This view is designed for GitHub Pages or local browser viewing. The layout is fixed across time so changes in
          connectivity reflect network evolution rather than node movement.
        </div>
      </div>
    </div>
  </div>
  <script>
    const data = {json.dumps(payload)};
    const svg = document.getElementById('viz');
    const slider = document.getElementById('slider');
    const playBtn = document.getElementById('playBtn');
    const sliderLabel = document.getElementById('sliderLabel');
    const dateLabel = document.getElementById('dateLabel');
    const statDirect = document.getElementById('statDirect');
    const statIndirect = document.getElementById('statIndirect');
    const statConnected = document.getElementById('statConnected');
    const statEdges = document.getElementById('statEdges');

    const width = 920;
    const height = 760;
    const margin = 56;
    let playing = false;
    let timer = null;

    function project(pos) {{
      return {{
        x: width / 2 + pos.x * (width / 2 - margin),
        y: height / 2 - pos.y * (height / 2 - margin)
      }};
    }}

    function nodeColor(node) {{
      if (node.iso === 'USA') return data.colors.usa;
      return data.colors[node.status] || data.colors.disconnected;
    }}

    function shortNum(value) {{
      if (value === null || value === undefined || Number.isNaN(value)) return 'NA';
      return Math.abs(value) >= 10 ? value.toFixed(1) : value.toFixed(2);
    }}

    function render(frameIndex) {{
      const frame = data.frames[frameIndex];
      const coord = {{}};
      frame.nodes.forEach(node => {{
        coord[node.iso] = project(data.positions[node.iso]);
      }});

      const edgeMarkup = frame.edges.map(edge => {{
        const a = coord[edge[0]];
        const b = coord[edge[1]];
        return `<line x1="${{a.x}}" y1="${{a.y}}" x2="${{b.x}}" y2="${{b.y}}" stroke="${{data.colors.edge}}" stroke-width="1.1" stroke-opacity="0.42" />`;
      }}).join('');

      const nodeMarkup = frame.nodes.map(node => {{
        const p = coord[node.iso];
        const r = Math.max(4, Math.sqrt(node.size) * 0.68);
        const label = {json.dumps(sorted(LABEL_ISOS))}.includes(node.iso) || node.iso === 'USA';
        const title = `${{node.iso}} | dist_USA: ${{node.dist_USA ?? 'NA'}} | incloseness: ${{shortNum(node.incloseness)}} | beta_12m: ${{shortNum(node.beta_12m)}}`;
        return `
          <g>
            <circle cx="${{p.x}}" cy="${{p.y}}" r="${{r}}" fill="${{nodeColor(node)}}" stroke="white" stroke-width="0.8">
              <title>${{title}}</title>
            </circle>
            ${{label ? `<text x="${{p.x}}" y="${{p.y - r - 4}}" text-anchor="middle" font-size="10" fill="#243447">${{node.iso}}</text>` : ''}}
          </g>
        `;
      }}).join('');

      svg.innerHTML = `
        <rect x="0" y="0" width="${{width}}" height="${{height}}" fill="transparent"></rect>
        ${{edgeMarkup}}
        ${{nodeMarkup}}
      `;

      slider.value = frameIndex;
      sliderLabel.textContent = frame.label;
      dateLabel.textContent = frame.label;
      statDirect.textContent = frame.summary.direct;
      statIndirect.textContent = frame.summary.indirect;
      statConnected.textContent = frame.summary.connected;
      statEdges.textContent = frame.summary.edges;
    }}

    function togglePlay() {{
      if (playing) {{
        clearInterval(timer);
        playing = false;
        playBtn.textContent = 'Play';
        return;
      }}
      playing = true;
      playBtn.textContent = 'Pause';
      timer = setInterval(() => {{
        const next = (Number(slider.value) + 1) % data.frames.length;
        render(next);
      }}, 220);
    }}

    slider.addEventListener('input', (e) => render(Number(e.target.value)));
    playBtn.addEventListener('click', togglePlay);
    render(0);
  </script>
</body>
</html>
"""

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    return json_path, html_path


def write_report(panel_df: pd.DataFrame, lines_df: pd.DataFrame, payload: dict, out_paths: list[str]):
    report_path = os.path.join(OUT_DIR, "network_visual_report.txt")
    counts = []
    for ym in STATIC_DATES:
        edges = active_edges(lines_df, ym)
        nodes = node_snapshot(panel_df, ym, sorted(panel_df["iso3"].dropna().unique().tolist()))
        direct = sum(node["status"] == "direct" for node in nodes)
        indirect = sum(node["status"] == "indirect" for node in nodes)
        connected = sum(node["status"] == "connected" for node in nodes)
        counts.append((ym, len(edges), direct, indirect, connected))

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("Network Visuals Report\n")
        f.write("======================\n\n")
        f.write("Inputs\n")
        f.write(f"- Panel file: {PANEL_FILE}\n")
        f.write(f"- Line-level file: {LINES_FILE}\n")
        f.write("- Edge filter: bilateral USD-related lines (currency_of_deal contains USD or source_currency == USD), excluding pooled funds.\n\n")
        f.write("Static snapshot summary\n")
        for ym, n_edges, direct, indirect, connected in counts:
            f.write(
                f"- {ym}: edges={n_edges}, direct={direct}, indirect={indirect}, further_connected={connected}\n"
            )
        f.write("\nAnimation\n")
        f.write(f"- Frames: {len(payload['frames'])}\n")
        f.write(f"- Date range: {payload['frames'][0]['date']} to {payload['frames'][-1]['date']}\n\n")
        f.write("Outputs\n")
        for path in out_paths:
            f.write(f"- {path}\n")

    return report_path


def main():
    ensure_dir(OUT_DIR)
    print("Loading panel and line-level data ...", flush=True)
    panel_df = load_panel()
    lines_df = load_lines()

    print("Building static paper figure ...", flush=True)
    pos, png_path, pdf_path = build_static_figure(panel_df, lines_df)

    print("Building GitHub animation payload ...", flush=True)
    payload = build_animation_payload(panel_df, lines_df, pos)
    json_path, html_path = write_html(payload)

    report_path = write_report(panel_df, lines_df, payload, [png_path, pdf_path, html_path, json_path])

    print("Done.")
    print(png_path)
    print(pdf_path)
    print(html_path)
    print(json_path)
    print(report_path)


if __name__ == "__main__":
    main()

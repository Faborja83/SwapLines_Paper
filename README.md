# SwapLines Paper

Research repository for the paper on central bank swap lines, monetary co-movement, and the global financial cycle.

## Repository Structure

- `paper/` manuscript source and compiled drafts
- `analysis/` panel construction, econometric scripts, and generated outputs
- `state/` project status and requirements documents
- `quality_reports/` project quality tracking

## Network Visuals

The repository includes two communication assets built from the USD swap-line network:

- Static paper figure: `analysis/network_visuals/paper_network_snapshots.png`
- Interactive GitHub view: `analysis/network_visuals/github_network_animation.html`
- GitHub Pages animation entry point: `docs/index.html`

### Static Snapshot Figure

![USD swap-line network snapshots](analysis/network_visuals/paper_network_snapshots.png)

### Interactive View

Open `analysis/network_visuals/github_network_animation.html` in a browser to explore the time-varying USD swap-line network from 2000 to 2025.

For a hosted version, enable GitHub Pages from the `docs/` folder and open the published site entry point at `docs/index.html`.

## Key Files

- `analysis/panel_master.csv` merged monthly panel used in the paper
- `analysis/csdid_analysis.py` staggered DiD benchmark
- `analysis/lp_network.py` local-projection network specification
- `analysis/network_visuals.py` script that generates the network figure and HTML animation

## Regenerating the Network Visuals

From the project root:

```powershell
python analysis\network_visuals.py
```

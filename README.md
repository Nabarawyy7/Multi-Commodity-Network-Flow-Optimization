# Multi-Commodity Network Flow Optimization

An Operations Research project that sends several commodities through a capacitated, undirected road network. Each commodity's path is found with Dijkstra's algorithm, and the remaining arc capacities are updated after every assignment.

## What it does
- Builds the network and draws it before any flow (`images/before_flow.png`)
- Finds a path per commodity with Dijkstra and sends flow along it, limited by the bottleneck capacity of the path
- Draws the network again with the assigned flows (`images/after_flow.png`)

## Run
```bash
pip install matplotlib networkx
python main.py
```

## Documentation
Full report: [`docs/Project_Report.pdf`](docs/Project_Report.pdf)

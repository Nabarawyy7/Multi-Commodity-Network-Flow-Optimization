# defaultdict is used for automatic dictionary initialization
from collections import defaultdict
import heapq
import math
import matplotlib.pyplot as plt
import networkx as nx
import random


# NETWORK DRAWING FUNCTION
# IMPORTANT TO KNOW THE INFO BELOW
# This function visualizes the network:
# The graph structure is UNDIRECTED (roads)
# Each edge shows TWO values (u->v and v->u)
def draw_network_with_arc_values(edges, title, filename):


    G = nx.Graph()

    # add edges based on the keys of the edges dictionary
    for (u, v) in edges:
        G.add_edge(u, v)

    # fixed layout so before/after plots look identical
    pos = nx.spring_layout(G, seed=5)

    plt.figure(figsize=(12, 9))

    # draw nodes, edges, and node labels
    nx.draw_networkx_nodes(G, pos, node_size=1200)
    nx.draw_networkx_edges(G, pos, width=2)
    nx.draw_networkx_labels(G, pos, font_size=14, font_weight='bold')

    # draw directional arc values near each endpoint of the edge
    for (i, j) in G.edges():
        xi, yi = pos[i]
        xj, yj = pos[j]

        # direction vector from i to j
        dx = xj - xi
        dy = yj - yi
        length = math.sqrt(dx*dx + dy*dy)
        ux, uy = dx / length, dy / length

        # offsets to avoid overlapping text
        linear_offset = 0.15
        perp_offset = 0.03

        #position for i -> j label
        pos_ij = (xi + ux*linear_offset - uy*perp_offset,
                  yi + uy*linear_offset + ux*perp_offset)

        #position for j -> i label
        pos_ji = (xj - ux*linear_offset - uy*perp_offset,
                  yj - uy*linear_offset + ux*perp_offset)

        # draw directional capacity values
        plt.text(*pos_ij, str(edges[(i, j)]),
                 fontsize=12, fontweight='bold',
                 ha='center', va='center')

        plt.text(*pos_ji, str(edges[(j, i)]),
                 fontsize=12, fontweight='bold',
                 ha='center', va='center')

    plt.title(title)
    plt.axis('off')
    plt.savefig(filename)
    print(f"The file was saved to {filename}")
    plt.close()



# INITIAL NETWORK DEFINITION
# each (u, v) pair represents a directed arc
# physically the network is undirected, but we model direction explicitly
edges = {
    ('a','b'):12, ('a','c'):22, ('a','d'):16,
    ('b','a'):23, ('b','c'):20, ('b','e'):23, ('b','f'):24,
    ('c','a'):9,  ('c','b'):25, ('c','d'):20, ('c','f'):22, ('c','g'):11,
    ('d','a'):24, ('d','c'):13, ('d','g'):22, ('d','h'):20,
    ('e','b'):7,  ('e','f'):25, ('e','i'):12,
    ('f','b'):5,  ('f','c'):12, ('f','e'):9,  ('f','g'):9,
    ('f','i'):17, ('f','j'):7,
    ('g','c'):20, ('g','d'):22, ('g','f'):21, ('g','h'):23, ('g','j'):14,
    ('h','d'):17, ('h','g'):6,  ('h','k'):13,
    ('i','e'):25, ('i','f'):5,  ('i','j'):24, ('i','l'):18,
    ('j','f'):10, ('j','g'):5,  ('j','i'):17, ('j','k'):23, ('j','l'):9,
    ('k','h'):20, ('k','j'):19, ('k','l'):8,
    ('l','i'):17, ('l','j'):16, ('l','k'):6
}



#OPTIONAL RANDOMIZATION
#This block randomizes capacities 
#comment it to return to the original values

random.seed(5)   # Fixed seed for reproducibility
for (u, v) in edges:
    edges[(u, v)] = random.randint(5, 40)


# Draw network before any flow
draw_network_with_arc_values(edges, "Initial Network", "before_flow.png")



# COMMODITY DATA
commodities = ['food', 'electronics', 'chemicals']

# takes input from the user to enter the demand of each commodity
demands = {}
for k in commodities:
    while True:
        try:
            value = int(input(f"Enter demand for {k}: "))
            if value <= 0:
                print("Demand must be a positive integer. Try again.")
            else:
                demands[k] = value
                break
        except ValueError:
            print("Please enter a valid integer.")

print("Demands entered:", demands)


# Single source and sink
source = 'a'
sink = 'l'

# track how much flow has been sent per commodity
flow_sent = defaultdict(int)

# Store paths taken for reporting
paths_taken = defaultdict(list)


# BUILD ADJACENCY LIST
adj = defaultdict(list)
for (u, v) in edges:
    adj[u].append(v)



# DIJKSTRA FOR PATH SELECTION
# Used as a heuristic to avoid bottlenecks
# Still uses Ford–Fulkerson residual updates
def dijkstra():
    # Distance from source
    dist = {source: 0}

    #parent pointers for path reconstruction
    parent = {}

    #track visited nodes
    visited = set()

    # priority queue (distance, node)
    pq = [(0, source)]

    while pq:
        cur_dist, u = heapq.heappop(pq)

        if u in visited:
            continue
        visited.add(u)

        # stop early when sink is reached
        if u == sink:
            return parent

        # undirected topology neighbors
        neighbors = set(adj[u] + [x for (x, y) in edges if y == u])

        for v in neighbors:
            #skip invalid directed arcs
            if (u, v) not in edges:
                continue

            # Skip edges with zero residual capacity
            cap = edges[(u, v)]
            if cap <= 0:
                continue

            # cost function prefers large capacity edges
            cost = 1.0 / (cap + 1e-6)
            new_dist = cur_dist + cost

            if v not in dist or new_dist < dist[v]:
                dist[v] = new_dist
                parent[v] = u
                heapq.heappush(pq, (new_dist, v))

    # No path from source to sink
    return None



# FORD–FULKERSON MULTI-COMMODITY LOOP

turn = 0
path_counter = 1
print("\nSTARTING FORD-FULKERSON ALGORITHM...\n")
while True:
    #Print which commodity is being processed
    #print(commodities[turn % 3] + " started" ) used for debugging


    # stop if all demands are satisfied
    if all(flow_sent[k] >= demands[k] for k in commodities):
        print("\nAll demands are satisfied. Stopping...")
        break

    # get the current commodity
    commodity = commodities[turn % 3]
    
    
    # check if the commodity's demand is satisfied
    if flow_sent[commodity] >= demands[commodity]:
        turn += 1
        continue
    
    
    parent = dijkstra()
    if not parent:
        print("\nNO PATH FOUND. STOPPING...")
        break


    # reconstruct path from sink back to source
    path = []
    v = sink
    while v != source:
        u = parent[v]
        path.append((u, v))
        v = u
    path.reverse()

    # compute bottleneck capacity of the path to get the smallest edge for the path flow (to avoid assigning  negative numbers to edges)
    bottleneck = min(edges[(u, v)] for (u, v) in path)

    # respect remaining demand
    remaining = demands[commodity] - flow_sent[commodity]
    delta = min(bottleneck, remaining)

    # Apply Ford–Fulkerson residual update
    for (u, v) in path:
        edges[(u, v)] -= delta
        edges[(v, u)] += delta

    # update bookkeeping
    flow_sent[commodity] += delta
    paths_taken[commodity].append((path_counter, path, delta))
    path_counter += 1
    #print(commodities[turn % 3] + " ended")   used for debugging
    turn += 1
    
    

# OUTPUT RESULTS
print("\n--- PATHS TAKEN PER COMMODITY ---")
for k in commodities:
    print(f"\n{k.upper()}:")
    for idx, p, f in paths_taken[k]:
        print(f"Path {idx}:",
              " -> ".join(u for u, v in p) + " -> l",
              "| Flow:", f)



print("\n-- FLOW PER COMMODITY --")
total_flow = 0
for k in commodities:
    print(f"{k}: {flow_sent[k]}")
    total_flow += flow_sent[k]

print(f"\nTOTAL NETWORK FLOW: {total_flow}")



"""print("\n--- FINAL EDGE VALUES ---")
for (u,v) in sorted(edges):
    print(f"({u},{v},{edges[(u,v)]})")
"""



Total_demand = 0
# demand satisfaction report
print("\n-- DEMAND SATISFACTION --")
for k in commodities:
    Total_demand += demands[k]
    print(f"{k}: {flow_sent[k]}/{demands[k]} "
          f"({100*flow_sent[k]/demands[k]:.1f}%)")



print(f"\nTOTAL DEMAND SATISFACTION: {total_flow}/{Total_demand} "
          f"({100*total_flow/Total_demand:.1f}%)\n")


# draw network after flow
draw_network_with_arc_values(edges, "Final Network After Flow", "after_flow.png")

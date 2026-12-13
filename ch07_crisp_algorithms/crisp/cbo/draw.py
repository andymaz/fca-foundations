import itertools
import matplotlib.pyplot as plt
from crisp_cbo import CBO
from context.table import Context
from util.util import Util


def unpack_concept(c):
    """Extract (extent, intent) regardless of Concept attribute naming."""
    for ext_name, int_name in [
        ("extent", "intent"),
        ("ext", "int"),
        ("obj", "attrib"),
        ("A", "B"),
        ("_Concept__extent", "_Concept__intent"),
        ("_Concept__ext", "_Concept__int"),
    ]:
        if hasattr(c, ext_name) and hasattr(c, int_name):
            return getattr(c, ext_name), getattr(c, int_name)

    collections = [
        v for v in vars(c).values()
        if isinstance(v, (list, set, tuple))
    ]
    if len(collections) >= 2:
        return collections[0], collections[1]
    raise AttributeError(f"Cannot find extent/intent on Concept: {vars(c)}")


def compute_covers(raw_concepts):
    """Find Hasse cover edges (parent -> child) where parent extent strictly contains child extent."""
    ext_sets = [set(ext) for ext, _ in raw_concepts]
    n = len(raw_concepts)
    edges = []
    for i in range(n):
        for j in range(n):
            if i != j and ext_sets[j] < ext_sets[i]:
                if not any(ext_sets[j] < ext_sets[k] < ext_sets[i] for k in range(n)):
                    edges.append((i, j))
    return edges


def count_crossings(layer_orders, edges):
    """Count total edge crossings between adjacent layers."""
    pos_x = {}
    for row in layer_orders:
        w = len(row)
        for idx, node in enumerate(row):
            pos_x[node] = idx - (w - 1) / 2.0

    crossings = 0
    for r in range(len(layer_orders) - 1):
        upper = set(layer_orders[r])
        lower = set(layer_orders[r + 1])
        layer_edges = [(u, v) for u, v in edges if u in upper and v in lower]
        for i in range(len(layer_edges)):
            u1, v1 = layer_edges[i]
            for j in range(i + 1, len(layer_edges)):
                u2, v2 = layer_edges[j]
                if (pos_x[u1] - pos_x[u2]) * (pos_x[v1] - pos_x[v2]) < 0:
                    crossings += 1
    return crossings


def optimize_layer_orders(layers, edges):
    """Find layer orderings with minimum edge crossings using Sugiyama sweeps."""
    sorted_levels = sorted(layers.keys())
    base_orders = [list(layers[lvl]) for lvl in sorted_levels]

    seed_idx = next((i for i, row in enumerate(base_orders) if len(row) > 1), 0)
    seed_nodes = base_orders[seed_idx]

    if len(seed_nodes) <= 6:
        candidates = list(itertools.permutations(seed_nodes))
    else:
        candidates = [
            seed_nodes[k:] + seed_nodes[:k] for k in range(len(seed_nodes))
        ] + [
            list(reversed(seed_nodes[k:] + seed_nodes[:k])) for k in range(len(seed_nodes))
        ]

    best_orders = None
    best_crossings = float("inf")

    for cand in candidates:
        orders = [list(row) for row in base_orders]
        orders[seed_idx] = list(cand)

        for _ in range(6):
            for r in range(1, len(orders)):
                prev_pos = {n: i - (len(orders[r - 1]) - 1) / 2.0 for i, n in enumerate(orders[r - 1])}
                def down_bary(node):
                    ps = [u for u, v in edges if v == node and u in prev_pos]
                    return sum(prev_pos[p] for p in ps) / len(ps) if ps else 0.0
                orders[r].sort(key=down_bary)

            for r in range(len(orders) - 2, -1, -1):
                next_pos = {n: i - (len(orders[r + 1]) - 1) / 2.0 for i, n in enumerate(orders[r + 1])}
                def up_bary(node):
                    cs = [v for u, v in edges if u == node and v in next_pos]
                    return sum(next_pos[c] for c in cs) / len(cs) if cs else 0.0
                orders[r].sort(key=up_bary)

        c = count_crossings(orders, edges)
        if c < best_crossings:
            best_crossings = c
            best_orders = orders
            if best_crossings == 0:
                break

    return best_orders


def draw_plain_lattice(
    util,
    concepts,
    output_file="lattice.png",
    figsize=None,
    node_color="white",
    x_spacing=1.6,
    y_spacing=1.2,
):
    raw_concepts = [unpack_concept(c) for c in concepts]
    edges = compute_covers(raw_concepts)

    # 1. Assign vertical layer = longest downward path from top concept
    in_deg = {i: 0 for i in range(len(raw_concepts))}
    for u, v in edges:
        in_deg[v] += 1

    node_layer = {i: 0 for i in range(len(raw_concepts))}
    queue = [i for i, d in in_deg.items() if d == 0]
    while queue:
        u = queue.pop(0)
        for src, v in edges:
            if src == u:
                node_layer[v] = max(node_layer[v], node_layer[u] + 1)
                in_deg[v] -= 1
                if in_deg[v] == 0:
                    queue.append(v)

    layers = {}
    for idx, lvl in node_layer.items():
        layers.setdefault(lvl, []).append(idx)

    ordered_layers = optimize_layer_orders(layers, edges)

    # 2. Assign coordinates and auto-scale figure dimensions
    pos = {}
    for row_idx, nodes_in_row in enumerate(ordered_layers):
        width = len(nodes_in_row)
        for col_idx, node_idx in enumerate(nodes_in_row):
            x = (col_idx - (width - 1) / 2.0) * x_spacing
            y = -row_idx * y_spacing
            pos[node_idx] = (x, y)

    if figsize is None:
        max_width = max(len(row) for row in ordered_layers)
        num_layers = len(ordered_layers)
        figsize = (max(4.5, max_width * 1.4), max(3.5, num_layers * 1.1))

    fig, ax = plt.subplots(figsize=figsize, dpi=300)

    # 3. Draw cover edges
    for u, v in edges:
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        ax.plot([x1, x2], [y1, y2], color="black", linewidth=1.0, zorder=1)

    label_bg = dict(facecolor="white", edgecolor="none", alpha=0.85, pad=1.2)

    # 4. Draw plain single-color nodes & reduced FCA labels
    for idx, (extent, intent) in enumerate(raw_concepts):
        x, y = pos[idx]
        ax.scatter(
            x, y,
            s=110,
            facecolor=node_color,
            edgecolor="black",
            linewidth=1.2,
            zorder=3,
        )

        parents = [u for u, v in edges if v == idx]
        children = [v for u, v in edges if u == idx]

        parent_ints = set(a for p in parents for a in raw_concepts[p][1])
        child_exts = set(o for ch in children for o in raw_concepts[ch][0])

        own_att = [util.attrib_names[a] for a in intent if a not in parent_ints]
        own_obj = [util.obj_names[o] for o in extent if o not in child_exts]

        if own_att:
            ax.text(
                x, y + 0.14, ",".join(own_att),
                ha="center", va="bottom",
                fontsize=10, fontweight="bold", color="black",
                bbox=label_bg, zorder=4,
            )
        if own_obj:
            ax.text(
                x, y - 0.15, ",".join(own_obj),
                ha="center", va="top",
                fontsize=10, color="black",
                bbox=label_bg, zorder=4,
            )

    ax.margins(0.18)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(output_file, bbox_inches="tight", dpi=300)
    print(f"Saved clean lattice to {output_file}")


if __name__ == "__main__":
    ctx = Context("../io/dav_11.csv")
    util = Util(ctx)
    cbo = CBO(util)
    cbo.generate_from(cbo.obj, util.up_arrow(cbo.obj), 0)

    # Leave figsize=None for automatic scaling, or pass e.g. figsize=(5.5, 4) to override
    draw_plain_lattice(
        util,
        cbo.get_concepts(),
        output_file="dav_11_lattice.png",
        node_color="red",
    )

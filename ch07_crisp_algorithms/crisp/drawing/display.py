import json
import matplotlib.pyplot as plt

def render_latviz_json(json_path, output_path="lattice.png", use_reduced_labels=True):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # LatViz JSON is a 3-element list: [metadata, {"Nodes": ...}, {"Arcs": ...}]
    nodes = {n["Index"]: n for n in data[1]["Nodes"]}
    arcs = data[2]["Arcs"]

    # Optional: map generic LatViz names back to your CSV names
    name_map = {
        "Obj 1": "w", "Obj 2": "x", "Obj 3": "y", "Obj 4": "z",
        "Att 1": "a", "Att 2": "b", "Att 3": "c", "Att 4": "d"
    }
    def map_names(names):
        return [name_map.get(name, name) for name in names]

    fig, ax = plt.subplots(figsize=(5, 4), dpi=300)

    # 1. Draw Hasse diagram edges (arcs)
    for arc in arcs:
        s = nodes[arc["S"]["Index"]]["Coordinate"]
        d = nodes[arc["D"]["Index"]]["Coordinate"]
        ax.plot([s["XCoor"], d["XCoor"]], [s["YCoor"], d["YCoor"]],
                color="#444444", linewidth=1.2, zorder=1)

    # 2. Draw nodes and concept labels
    for idx, node in nodes.items():
        x = node["Coordinate"]["XCoor"]
        y = node["Coordinate"]["YCoor"]
        ax.scatter(x, y, s=180, facecolor="red", edgecolor="#111111", linewidth=1.5, zorder=2)

        ext_names = map_names(node["Ext"]["Names"])
        int_names = map_names(node["Int"]["Names"])

        if use_reduced_labels:
            # Standard FCA reduced labeling: attribute above node, object below node
            parents = [nodes[a["S"]["Index"]] for a in arcs if a["D"]["Index"] == idx]
            children = [nodes[a["D"]["Index"]] for a in arcs if a["S"]["Index"] == idx]

            parent_ints = set(name for p in parents for name in map_names(p["Int"]["Names"]))
            child_exts = set(name for c in children for name in map_names(c["Ext"]["Names"]))

            own_att = [a for a in int_names if a not in parent_ints]
            own_obj = [o for o in ext_names if o not in child_exts]

            if own_att:
                ax.text(x, y - 28, ",".join(own_att), ha="center", va="bottom",
                        fontsize=10, fontweight="bold", color="#0b5394")
            if own_obj:
                ax.text(x, y + 32, ",".join(own_obj), ha="center", va="top",
                        fontsize=10, color="#333333")
        else:
            # Full concept label: <{extent}, {intent}>
            label = f"<{{{','.join(ext_names)}}}, {{{','.join(int_names)}}}>"
            ax.text(x, y - 28, label, ha="center", va="bottom", fontsize=8.5)

    # Flip Y-axis because canvas coordinates start at top-left (YCoor=40 is Top)
    ax.invert_yaxis()
    ax.margins(0.15)
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(output_path, bbox_inches="tight", dpi=300)
    print(f"Saved lattice diagram to {output_path}")

if __name__ == "__main__":
    # Change extension to .svg or .pdf for vector book figures
    render_latviz_json("../json/diagram.json", "../img/lattice_2.png", use_reduced_labels=True)

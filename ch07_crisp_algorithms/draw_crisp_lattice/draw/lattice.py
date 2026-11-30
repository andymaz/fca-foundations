import os
import time
import base64
import io
from pathlib import Path
from typing import List, Tuple

from PIL import Image
from pyvis.network import Network
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

# Your local modules
from algorithm.next_closure.closures import Closure
from context.table import Context


def visualise_lattice(
    concepts: List[Tuple[List[Tuple[str, float]], List[Tuple[str, float]]]],
    output_html: str = "lattice.html",
    label_with: str = "intent",
):
    """
    Build a concept lattice Hasse diagram using PyVis.
    """

    intents = [dict(c[1]) for c in concepts]
    n = len(concepts)

    # ---------------------------------------------------------
    # Strict fuzzy superset test
    # ---------------------------------------------------------
    def is_strict_superset(a, b):

        if a == b:
            return False

        for attr, deg in b.items():
            if a.get(attr, 0.0) < deg:
                return False

        return True

    # ---------------------------------------------------------
    # Build Hasse edges
    # ---------------------------------------------------------
    edges = []

    for i in range(n):
        for j in range(n):

            if i == j:
                continue

            if not is_strict_superset(intents[i], intents[j]):
                continue

            covered = False

            for k in range(n):

                if k in (i, j):
                    continue

                if (
                    is_strict_superset(intents[i], intents[k])
                    and is_strict_superset(intents[k], intents[j])
                ):
                    covered = True
                    break

            if not covered:
                edges.append((str(i), str(j)))

    # ---------------------------------------------------------
    # Create PyVis network
    # ---------------------------------------------------------
    net = Network(
        height="900px",
        width="100%",
        directed=False,
        bgcolor="white",
        font_color="black",
    )

    # ---------------------------------------------------------
    # Stable lattice layout
    # ---------------------------------------------------------
    net.set_options("""
    {
      "layout": {
        "hierarchical": {
          "enabled": true,
          "direction": "UD",
          "sortMethod": "directed",
          "levelSeparation": 140,
          "nodeSpacing": 170,
          "treeSpacing": 220
        }
      },

      "physics": {
        "enabled": false
      },

      "nodes": {
        "shape": "dot",
        "size": 10,
        "font": {
          "size": 16,
          "face": "arial",
          "color": "black"
        },
        "borderWidth": 2
      },

      "edges": {
        "smooth": false,        
        "color": {
          "color": "#444444"
        }
      }
    }
    """)

    # ---------------------------------------------------------
    # Add nodes
    # ---------------------------------------------------------
    for idx, (extent, intent) in enumerate(concepts):

        concept_id = str(idx)

        ext_names = [x[0] for x in extent]
        int_names = [x[0] for x in intent]

        ext_label = ", ".join(sorted(ext_names)) if ext_names else "∅"
        int_label = ", ".join(sorted(int_names)) if int_names else "∅"

        if label_with == "extent":
            if ext_label == "∅":
                label = "∅"
            else:
                label = "{" + ext_label + "}"
        elif label_with == "intent":
            if int_label == "∅":
                label = "∅"
            else:
                label = "{" + int_label + "}"

        elif label_with == "both":
            label = (
                f"E: {{{ext_label}}}\n"
                f"I: {{{int_label}}}"
            )

        else:
            label = concept_id

        # -----------------------------------------------------
        # SMALL RED NODES + LABELS OUTSIDE
        # -----------------------------------------------------
        net.add_node(
            concept_id,

            label=label,

            shape="dot",

            size=10,

            title=(
                f"Extent: {{{ext_label}}}\n"
                f"Intent: {{{int_label}}}"
            ),

            color={
                "background": "red",
                "border": "black",

                "highlight": {
                    "background": "red",
                    "border": "black"
                },

                "hover": {
                    "background": "red",
                    "border": "black"
                }
            },

            font={
                "color": "black",
                "size": 16,
                "face": "arial"
            },

            borderWidth=2
        )

    # ---------------------------------------------------------
    # Add edges
    # ---------------------------------------------------------
    for src, tgt in edges:
        net.add_edge(src, tgt)

    # ---------------------------------------------------------
    # Save HTML
    # ---------------------------------------------------------
    net.write_html(output_html, open_browser=False)

    print(f"[OK] HTML written -> {output_html}")


def patch_html_for_selenium(html_file_path: str):
    """
    Inject graphReady flag once vis-network stabilizes.
    """

    with open(html_file_path, "r", encoding="utf-8") as f:
        html = f.read()

    if "graphReady" in html:
        return

    injection = """
    <script type="text/javascript">

    window.graphReady = false;

    function waitForNetwork() {

        if (window.network) {

            network.once("stabilized", function () {
                window.graphReady = true;
            });

            setTimeout(function () {
                window.graphReady = true;
            }, 3000);

        } else {
            setTimeout(waitForNetwork, 100);
        }
    }

    waitForNetwork();

    </script>
    """

    html = html.replace("</body>", injection + "\n</body>")

    with open(html_file_path, "w", encoding="utf-8") as f:
        f.write(html)

    print("[OK] HTML patched for Selenium")


def export_lattice_to_png(
    html_filename: str,
    output_png_name: str,
    target_dir: str = "img"
):
    """
    Export PyVis HTML canvas to PNG using Selenium.
    """

    output_dir = Path(target_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    png_path = output_dir / output_png_name

    chrome_options = Options()

    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--window-size=2200,1800")

    driver = webdriver.Chrome(options=chrome_options)

    try:

        abs_path = os.path.abspath(html_filename)

        driver.get(f"file:///{abs_path}")

        # -----------------------------------------------------
        # Wait until graph is stabilized
        # -----------------------------------------------------
        for _ in range(100):

            ready = driver.execute_script(
                "return window.graphReady === true;"
            )

            if ready:
                break

            time.sleep(0.1)

        time.sleep(1.5)

        # -----------------------------------------------------
        # Extract latest canvas
        # -----------------------------------------------------
        js = """
        const canvases = document.querySelectorAll('canvas');

        if (canvases.length === 0) {
            return null;
        }

        const canvas = canvases[canvases.length - 1];

        return canvas.toDataURL('image/png');
        """

        image_data = driver.execute_script(js)

        if image_data is None:
            raise RuntimeError("Canvas extraction failed.")

        # -----------------------------------------------------
        # Decode image
        # -----------------------------------------------------
        encoded = image_data.split(",")[1]

        image_bytes = base64.b64decode(encoded)

        image = Image.open(io.BytesIO(image_bytes))

        # -----------------------------------------------------
        # Force white background
        # -----------------------------------------------------
        if image.mode in ("RGBA", "LA"):

            background = Image.new(
                "RGB",
                image.size,
                "white"
            )

            background.paste(
                image,
                mask=image.split()[3]
            )

            image = background

        # -----------------------------------------------------
        # Save PNG
        # -----------------------------------------------------
        image.save(str(png_path))

        print(f"[OK] PNG exported -> {png_path}")

    finally:
        driver.quit()


if __name__ == "__main__":

    # filename = "../io/dav_11.csv"
    filename = "../io/Xg.csv"

    ctx = Context(filename)

    closure = Closure(ctx)

    concepts_raw = closure.next_closure()

    named_concepts = []

    for ext_idxs, int_idxs in concepts_raw:

        extent = [(ctx.obj[i], 1.0) for i in ext_idxs]

        intent = [(ctx.attrib[j], 1.0) for j in int_idxs]

        named_concepts.append((extent, intent))

    # Sort by intent size
    named_concepts.sort(
        key=lambda x: len(x[1]),
        reverse=True
    )

    # html_file = "dav_11.html"
    html_file = "Xg.html"

    visualise_lattice(
        named_concepts,
        output_html=html_file,
        label_with="intent"
    )

    patch_html_for_selenium(html_file)

    export_lattice_to_png(
        html_file,
        #"dav_11.png"
        "Xg.png"
    )

    print("\nAll tasks completed successfully.")
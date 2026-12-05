import argparse
import nbformat
from nbclient import NotebookClient
import base64
from pathlib import Path
import webbrowser

BASE_DIR = Path(__file__).resolve().parent

parser = argparse.ArgumentParser()
parser.add_argument("selection")
args = parser.parse_args()

selection = args.selection.upper()

with open(BASE_DIR / "RespVirusTracker.ipynb") as f:
    notebook = nbformat.read(f, as_version = 4)

notebook.cells.append(
    nbformat.v4.new_code_cell("%matplotlib inline")
)



if selection in ["FLU", "COVID", "RSV"]:
    function = f"plot{selection.lower()}hm()"
else:
    function = f"plot_state('{selection}')"
notebook.cells.append(
    nbformat.v4.new_code_cell(function)
)

client = NotebookClient(notebook, timeout = None)

client.execute()
print("Executed")

outputs = notebook.cells[-1].outputs
print("Number of outputs:",  len(outputs))
for output in outputs:
    if output.output_type == "display_data":
        image_data = output.data["image/png"]
        break
if image_data:
    output_dir = BASE_DIR / "outputs"
    output_dir.mkdir(exist_ok = True)

    image_path = output_dir / f"{selection.lower()}.png"

    image_path.write_bytes(base64.b64decode(image_data))

    print("Image saved to:", image_path.resolve())

    webbrowser.open(image_path.resolve().as_uri())
else:
    print("No image found")
    
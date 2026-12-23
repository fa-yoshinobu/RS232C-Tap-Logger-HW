"""Regenerate the board images with KiCad 10 and headless Chrome."""
import os
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KICAD = Path("C:/Program Files/KiCad/10.0/bin")
CHROME = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")
BOARD = ROOT / "pcb" / "RS232C-Tap-Logger.kicad_pcb"

IMAGES = (
    ("docs/design/PCB_Routing_Front.png", 2000, 2000, "F.Cu,F.Silkscreen,Edge.Cuts"),
    ("docs/design/PCB_Routing_Back.png", 2000, 2000, "B.Cu,B.Silkscreen,Edge.Cuts", "--mirror"),
    ("docs/design/PCB_Routing_Both.png", 2000, 2000, "F.Cu,B.Cu,B.Silkscreen,F.Silkscreen,Edge.Cuts"),
    ("enclosure/drawings/PCBA_Front.png", 1768, 1768, "top"),
    ("enclosure/drawings/PCBA_Back.png", 1768, 1768, "bottom"),
)


def rasterize_svg(svg, output, width, height):
    html = svg.with_suffix(".html")
    html.write_text(
        f'<body style="margin:0;background:white"><img src="{svg.name}" '
        f'style="display:block;width:{width}px;height:{height}px;object-fit:contain">',
        encoding="utf-8",
    )
    subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--allow-file-access-from-files", f"--user-data-dir={svg.parent / 'chrome'}",
         f"--window-size={width},{height}", f"--screenshot={output}", html.as_uri()],
        check=True, capture_output=True,
    )


def plot_svg(output, layers, *flags):
    subprocess.run(
        [KICAD / "kicad-cli.exe", "pcb", "export", "svg", "--mode-single",
         "--fit-page-to-board", "--exclude-drawing-sheet", *flags,
         "--layers", layers, "-o", output, BOARD],
        check=True,
    )


def main():
    env = os.environ.copy()
    env.setdefault("PCB_RULE_ROOT", str(ROOT.parent / "PCB_Rule"))
    # Render into temporary files so a failed command cannot replace a published image.
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        work = Path(temp)
        for path, width, height, layers_or_side, *flags in IMAGES:
            output = work / Path(path).name
            expected = width, height
            if layers_or_side in ("top", "bottom"):
                # KiCad 10 removes its 16 px render margin on each edge.
                expected = width - 32, height - 32
                subprocess.run(
                    [KICAD / "kicad-cli.exe", "pcb", "render", "--side", layers_or_side,
                     "--width", str(width), "--height", str(height), "--quality", "basic", "--zoom", "0.85",
                     "-o", output, BOARD],
                    check=True, env=env,
                )
            else:
                svg = output.with_suffix(".svg")
                plot_svg(svg, layers_or_side, *flags)
                rasterize_svg(svg, output, width, height)
            with output.open("rb") as png:
                header = png.read(24)
            if header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", header[16:24]) != expected:
                raise ValueError(f"Unexpected PNG dimensions: {path}")
            output.replace(ROOT / path)
            print(f"Wrote {path} ({expected[0]} x {expected[1]})", flush=True)


if __name__ == "__main__":
    main()

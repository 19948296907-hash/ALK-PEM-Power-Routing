"""Shared paths and fonts for all figure scripts."""
import csv
import os
from pathlib import Path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = Path(__file__).resolve().parent
INPUTS = HERE.parent / "Numerics" / "inputs"
RESULTS = Path(os.environ.get("NUMERIC_RESULTS", HERE.parent / "Numerics" / "results"))
OUTPUT = Path(os.environ.get("FIGURE_OUTPUT", HERE / "rendered"))
OUTPUT.mkdir(exist_ok=True,parents=True)


def read_table(folder,name):
    with (folder/name).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def register():
    folders = [HERE / "fonts"]
    if os.getenv("FIGURE_FONTS"):
        folders.insert(0,Path(os.environ["FIGURE_FONTS"]))
    if os.getenv("WINDIR"):
        folders.append(Path(os.environ["WINDIR"]) / "Fonts")
    folders += [Path("/System/Library/Fonts/Supplemental"),Path("/Library/Fonts"),
                Path("/usr/share/fonts/truetype/liberation2"),Path("/usr/share/fonts/truetype/liberation")]
    choices = [("arial.ttf","arialbd.ttf","ariali.ttf"),
               ("Arial.ttf","Arial Bold.ttf","Arial Italic.ttf"),
               ("LiberationSans-Regular.ttf","LiberationSans-Bold.ttf","LiberationSans-Italic.ttf")]
    for folder in folders:
        for family in choices:
            if all((folder/name).is_file() for name in family):
                for role,fn in zip(("R","B","I"),family):
                    pdfmetrics.registerFont(TTFont(role,str(folder/fn)))
                return
    raise FileNotFoundError("Set FIGURE_FONTS to an Arial or Liberation Sans TTF directory with regular, bold and italic.")


register()

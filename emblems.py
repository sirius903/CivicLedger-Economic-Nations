"""Compile original monochrome path glyphs to a tintable Unciv texture atlas."""

import json, subprocess, tempfile
from pathlib import Path

d = Path(__file__).resolve().parent


def load(file):
    return [x["name"] for x in json.loads((d / "jsons" / f"{file}.json").read_text())]


# Exact 100 unit em grid, two units of atlas padding.
paths = [
    # Pine above a river
    "M50 4 L28 34 H38 L19 54 H32 L12 73 H44 V83 H56 V73 H88 L68 54 H81 L62 34 H72 Z M16 80 Q29 73 41 86 Q51 94 61 85 Q74 73 86 80 L80 89 Q72 85 64 93 Q49 102 34 92 Q26 85 20 89 Z",
    # Crown and anchor
    "M26 9 L42 19 50 4 58 19 74 9 68 31 H32 Z M44 35 H56 V43 H77 V53 H56 V79 Q72 74 76 65 L68 63 93 54 90 80 84 73 Q74 89 50 96 Q26 89 16 73 L10 80 7 54 32 63 24 65 Q28 74 44 79 V53 H23 V43 H44 Z",
    # square rig
    "M46 5 H54 V63 H46 Z M41 14 V34 H18 Z M59 14 L83 34 H59 Z M41 39 V63 H8 L18 39 Z M59 39 H82 L92 63 H59 Z M8 68 H92 L77 85 H23 Z M28 89 H72 L64 95 H36 Z",
    # Swiss cross on mountain
    "M43 6 H57 V19 H70 V33 H57 V46 H43 V33 H30 V19 H43 Z M4 81 L28 43 41 60 50 50 60 61 72 43 96 81 H78 L72 68 60 83 50 71 39 83 27 68 22 81 Z M26 87 H74 L65 94 H35 Z",
    # wheat
    "M50 3 Q31 23 50 36 Q69 23 50 3 Z M45 43 Q38 27 18 24 Q20 43 45 48 Z M55 43 Q62 27 82 24 Q80 43 55 48 Z M45 63 Q36 46 12 45 Q17 66 45 68 Z M55 63 Q64 46 88 45 Q83 66 55 68 Z M46 83 Q36 67 17 68 Q24 85 46 88 V98 H54 V88 Q76 85 83 68 Q64 67 54 83 L54 49 H46 Z",
    # palm and oil droplet
    "M47 36 Q22 32 14 55 Q13 32 31 26 Q22 22 8 34 Q19 11 40 19 L50 3 60 19 Q81 11 92 34 Q78 22 69 26 Q87 32 86 55 Q78 32 53 36 L56 48 H44 Z M50 49 C44 60 30 70 32 81 C36 102 64 102 68 81 C70 70 56 60 50 49 Z M40 77 Q41 91 53 90 Q39 96 40 77 Z",
    # container crane
    "M13 21 L72 10 87 22 V32 H12 Z M26 36 H39 L46 78 H34 L31 58 24 78 H12 Z M63 36 H70 V46 L89 57 H44 L63 46 Z M48 61 H59 V78 H48 Z M64 61 H75 V78 H64 Z M80 61 H91 V78 H80 Z M15 83 H86 L76 92 H25 Z",
    # twin city gates
    "M11 26 L24 8 37 26 Z M63 26 L76 8 89 26 Z M13 31 H35 V47 H45 V39 H55 V47 H65 V31 H87 V78 H61 V65 A11 11 0 0 0 39 65 V78 H13 Z M20 37 V47 H27 V37 Z M73 37 V47 H80 V37 Z M18 83 H82 L72 93 H28 Z",
    # ledger
    "M17 13 H81 V87 H17 V76 H9 V68 H17 V54 H9 V46 H17 V32 H9 V24 H17 Z M30 26 H68 V34 H30 Z M30 46 H68 V54 H30 Z M30 66 H55 V74 H30 Z",
    # warehouse
    "M6 39 L50 9 94 39 V46 H6 Z M15 51 H85 V87 H70 V60 H30 V87 H15 Z M36 66 H64 V73 H36 Z M36 78 H64 V87 H36 Z",
    # scout
    "M6 48 L23 26 55 16 81 29 94 51 68 48 58 41 26 56 Z M26 62 L57 49 73 57 65 79 46 94 28 80 Z M41 65 L63 59 53 69 Z",
    # sepoy
    "M15 38 Q15 14 43 13 L70 20 Q85 25 84 41 L48 30 Z M17 43 L47 35 84 46 76 55 50 46 23 54 Z M25 59 L51 51 74 60 67 81 50 94 33 81 Z M36 63 L47 67 38 70 Z M64 63 L53 67 62 70 Z",
]
names = (
    [("NationIcons/" + n, i) for i, n in enumerate(load("Nations"))]
    + [
        ("BuildingIcons/" + n, 8 if i % 2 else 9)
        for i, n in enumerate(load("Buildings"))
    ]
    + [("UnitIcons/" + n, j) for n, j in zip(load("Units"), [10, 11, 2])]
)
svg = '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="384">'
for i, path in enumerate(paths):
    svg += f'<path fill="white" fill-rule="evenodd" transform="translate({128*(i%4)+4} {128*(i//4)+4}) scale(1.2)" d="{path}"/>'
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp) / "marks.svg"
    p.write_text(svg + "</svg>")
    subprocess.run(["inkscape", str(p), "-o", str(d / "Charters.png")], check=True)
atlas = "\nCharters.png\nsize: 512, 384\nformat: RGBA8888\nfilter: Linear, Linear\nrepeat: none\n"
for tag, i in names:
    atlas += f"{tag}\n  rotate: false\n  xy: {128*(i%4)+2}, {128*(i//4)+2}\n  size: 124, 124\n  orig: 124, 124\n  offset: 0, 0\n  index: -1\n"
(d / "Charters.atlas").write_text(atlas)
(d / "Atlases.json").write_text('["Charters"]\n')

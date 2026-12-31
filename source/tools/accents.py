"""Generate small GTK 3 variants sharing the installed Platinum widget and panel rules."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]/'payload/themes'
for name, palette in {
    'Lagoon': '006361 008482 66CCCC BBE9E5',
    'Fern': '315D29 477C38 94C681 D2EBC6',
    'Ochre': '854600 A66216 E8AD52 FFE0AC',
    'Berry': '92294E B64569 E892AC F8CEE0',
    'Plum': '683488 8550A7 C196DE E7CDF6',
}.items():
    path = root/f'Platinum-{name}/gtk-3.0/gtk.css'
    path.parent.mkdir(parents=True, exist_ok=True)
    css = '@import url("../../Platinum/gtk-3.0/gtk.css");\n'
    for role, value in zip(('select','focus','thumb','glint'), palette.split(), strict=True):
        css += f'@define-color pt_{role} #{value};\n'
    css += '@define-color pt_menu_edge shade(@pt_select, 0.66);\n'
    path.write_text(css)

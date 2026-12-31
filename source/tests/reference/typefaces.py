"""Measure G01 text in a private Fontconfig directory. No downloads or installation."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / 'fonts'
MAC = FONTS / 'macfonts'
TARGETS = {'File': (20, 9), 'Developer': (64, 11), 'Infinite HD': (63, 9),
           'ADB Parser': (56, 8), 'Open': (30, 11), 'OK': (15, 9)}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def match(name):
    return Path(subprocess.check_output(['fc-match', '-f', '%{file}', name], text=True))


def stage(directory, sources):
    subprocess.run(['sha256sum', '-c', '--quiet', 'SHA256SUMS'], cwd=FONTS, check=True)
    faces = {
        'Overpass': match('Overpass'),
        'Overpass Bold': match('Overpass:style=Bold'),
        'System Charcoal': MAC / 'Charcoal_10.11/System Charcoal SFNSText-Regular.ttf',
        'ChicagoFLF': MAC / 'Macintosh OS 9/ChicagoFLF.ttf',
        'Geneva_12': MAC / 'Macintosh OS 1-6/OS X/Geneva_12.dfont',
        'Geneva_24': MAC / 'Macintosh OS 1-6/OS X/Geneva_24.dfont',
        'Monaco_11': MAC / 'Macintosh OS 1-6/OS X/Monaco_11.dfont',
    }
    if sources:
        with (FONTS / 'comparisons.tsv').open() as manifest:
            for item in csv.DictReader(manifest, delimiter='\t'):
                path = sources / item['repository'] / item['path']
                check(hashlib.sha256(path.read_bytes()).hexdigest() == item['sha256'], path)
                if item['repository'].startswith('todylu/'):
                    continue  # Modified Monaco shares a family name with the period candidate.
                faces[{'MONACO': 'Monaco', 'Chicago v0.5.5': 'Chicago',
                       'Charcoal': 'Charcoal'}[path.stem]] = path
    for name, path in faces.items():
        shutil.copyfile(path, directory / (name + path.suffix))
    config = directory / 'fonts.conf'
    config.write_text('<fontconfig><dir prefix="relative">.</dir>'
                      f'<cachedir>{directory}/cache</cachedir></fontconfig>')
    os.environ['FONTCONFIG_FILE'] = str(config)
    os.environ['XDG_CACHE_HOME'] = str(directory)
    for name, path in faces.items():
        pattern = name if name != 'Overpass Bold' else 'Overpass:style=Bold'
        check(match(pattern).resolve() == directory / (name + path.suffix), name)
    check(match('AbsentTestFace,Overpass') == match('Overpass'), 'fallback')
    return faces


def render(out, faces):
    import cairo
    import gi
    gi.require_version('Pango', '1.0')
    gi.require_version('PangoCairo', '1.0')
    from gi.repository import Pango, PangoCairo

    def draw(cr, face, size, text, x, y, smooth=True):
        opts = cairo.FontOptions()
        opts.set_antialias(cairo.ANTIALIAS_GRAY if smooth else cairo.ANTIALIAS_NONE)
        opts.set_hint_style(cairo.HINT_STYLE_FULL)
        cr.set_font_options(opts)
        layout = PangoCairo.create_layout(cr)
        desc = Pango.FontDescription.from_string(face)
        desc.set_absolute_size(round(size * Pango.SCALE))
        layout.set_font_description(desc)
        layout.set_text(text, -1)
        check(layout.get_unknown_glyphs_count() == 0, (face, text))
        run = layout.get_iter().get_run()
        resolved = run.item.analysis.font.describe().get_family()
        expected = 'Overpass' if face.startswith(('AbsentTestFace', 'Overpass')) else face
        check(resolved == expected, (face, resolved))
        cr.move_to(x, y)
        PangoCairo.show_layout(cr, layout)
        return layout.get_pixel_size()

    def measure(face, size, text, smooth):
        surface = cairo.ImageSurface(cairo.FORMAT_A8, 320, 64)
        cr = cairo.Context(surface)
        advance, height = draw(cr, face, size, text, 5, 5, smooth)
        surface.flush()
        pixels = [(divmod(i, 320), a) for i, a in enumerate(bytes(surface.get_data())) if a]

        def bounds(threshold):
            ink = [pos for pos, alpha in pixels if alpha >= threshold]
            if not ink:
                return 0, 0
            ys, xs = zip(*ink)
            check(min(xs) and min(ys) and max(xs) < 319 and max(ys) < 63, 'probe clipped')
            return max(xs)-min(xs)+1, max(ys)-min(ys)+1

        check(pixels, (face, text))
        return *bounds(255), advance, height, *bounds(128)

    check(measure('AbsentTestFace,Overpass', 13, 'File', True) ==
          measure('Overpass', 13, 'File', True), 'Pango fallback')
    rows = []
    with (out / 'metrics.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['face', 'mode', 'px', 'scale', 'sample', 'width', 'height',
                         'advance', 'line', 'half_width', 'half_height', 'target_width', 'target_height', 'error'])
        for face in faces:
            if face == 'Geneva_24':
                continue
            bitmap = face in ('Geneva_12', 'Monaco_11')
            sizes = [int(face.split('_')[1])] if bitmap else list(range(9, 16))
            if face == 'Overpass':
                sizes += [8.5*96/72, 9.5*96/72]
            for smooth in ([False] if bitmap else [False, True]):
                scores = {}
                for size in sizes:
                    for scale in ([1] if face == 'Monaco_11' else [1, 2]):
                        actual = 'Geneva_24' if scale == 2 and face == 'Geneva_12' else face
                        for text, (w, h) in TARGETS.items():
                            data = measure(actual, size*scale, text, smooth)
                            error = abs(data[0]-w*scale) + abs(data[1]-h*scale)
                            writer.writerow([actual, 'gray' if smooth else 'mono', round(size, 3),
                                             scale, text, *data, w*scale, h*scale, error])
                            if text != 'ADB Parser':
                                scores[size, scale] = scores.get((size, scale), 0) + error
                best = min(sizes, key=lambda px: scores[px, 1])
                rows.append((face, smooth, best, scores))
    for scale in (1, 2):
        sheet = cairo.ImageSurface(cairo.FORMAT_RGB24, 918*scale, (62+32*len(rows))*scale)
        cr = cairo.Context(sheet)
        cr.set_source_rgb(1, 1, 1)
        cr.paint()
        cr.scale(scale, scale)
        cr.set_source_rgb(.08, .15, .28)
        cr.rectangle(0, 0, 918, 42)
        cr.fill()
        cr.set_source_rgb(1, 1, 1)
        draw(cr, 'Overpass Bold', 16, 'Platinum   ·   Type   '+str(scale)+'x', 14, 10)
        draw(cr, 'Overpass', 13, 'Mode        Base px    Error       G01 specimens', 208, 12)
        for i, (face, smooth, size, score) in enumerate(rows):
            y = 42 + 32*i
            if i % 2 == 0:
                cr.set_source_rgb(.93, .94, .96)
                cr.rectangle(0, y, 918, 32)
                cr.fill()
            cr.set_source_rgb(0, 0, 0)
            for x, label in [(14, 'Geneva_24' if scale == 2 and face == 'Geneva_12' else face), (208, 'gray' if smooth else 'mono'),
                             (276, f'{size:.3g}'), (340, str(score.get((size, scale), '-')))]:
                draw(cr, 'Overpass', 13, label, x, y+7)
            if scale == 2 and face == 'Monaco_11':
                draw(cr, 'Overpass', 13, 'No matching double-size strike tested', 400, y+7)
            else:
                actual = 'Geneva_24' if scale == 2 and face == 'Geneva_12' else face
                width, height = draw(cr, actual, size, 'File    Developer    Infinite HD    ADB Parser    Open    OK', 400, y+7, smooth)
                check(width < 518 and height <= 25, (face, width, height))
        sheet.write_to_png(str(out / f'type-{scale}x.png'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--sources', type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        render(args.out, stage(Path(temp), args.sources))

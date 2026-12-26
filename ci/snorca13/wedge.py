"""A 30 x 12 mm coupon. The front edge grows by 0.5 mm per mm of height."""
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from regression import wall, run, MODEL, META, PROJECT, SUB
from math import isfinite, hypot
from hashlib import sha256


def fixture(path, template, mode):
    split = mode.endswith('-half')
    mode = mode.split('-')[0]
    physical = mode != 'mixed'
    assert mode in ('mixed', 'draft', 'plain', 'minimum')
    base = path.with_name(path.stem+'-body.3mf')
    wall(base, template, ('sublayer',), 0.3)
    with ZipFile(base) as src, ZipFile(path, 'x', ZIP_DEFLATED) as target:
        for name in src.namelist():
            data = src.read(name)
            if name == MODEL:
                # The plate transform puts the base of the front edge at y=100.
                data = data.replace(b'y="0" z="4.2"', b'y="-2.1" z="4.2"')
                assert data.count(b'y="-2.1"') == 6
                if physical:
                    # One unpainted, 30 mm wide object before choosing its first mix.
                    for unused in (2, 3):
                        data, n = re.subn(rb'<object id="' + str(unused).encode() + rb'".*?</object>', b'', data)
                        assert n == 1
                        data, n = re.subn(rb'<component objectid="' + str(unused).encode() + rb'" />', b'', data)
                        assert n == 1
                    data = data.replace(b'x="10"', b'x="30"')
                    assert data.count(b'x="30"') == 4
            if name == META:
                doc = ET.fromstring(data)
                obj = doc.find('object')
                for key in ('uniform', 'backing', 'bond'):
                    ET.SubElement(obj, 'metadata', key='chromamatter_transparent_shell_'+key, value='1')
                if split:
                    ET.SubElement(obj, 'metadata', key='chromamatter_transparent_shell_half_pitch', value='1')
                if physical:
                    for unused in obj.findall('part')[1:]:
                        obj.remove(unused)
                    for item in obj.findall('part/metadata'):
                        if item.get('key') in ('extruder', 'wall_filament', 'solid_infill_filament', 'sparse_infill_filament'):
                            item.set('value', '2')
                    sub = obj.find(f'metadata[@key="{SUB}"]')
                    if mode != 'draft':
                        obj.remove(sub)
                    else:
                        sub.set('value', json.dumps(dict(schema=1, recipe=0, minimum_mm=0.04, order=[1, 2, 3, 4]), separators=(',', ':')))
                data = ET.tostring(doc, encoding='utf-8', xml_declaration=True)
            if name == PROJECT:
                settings = json.loads(data)
                assert not settings.get('post_process')
                if mode == 'minimum':
                    settings['min_layer_height'] = ['0.10', '0.08', '0.08', '0.08']
                    data = json.dumps(settings).encode()
            target.writestr(name, data)

def section(text):
    # Intersect individual positive extrusion strokes with three vertical planes.
    height = width = x = y = tool = role = None
    layer = 0
    samples = {}
    for line in text.splitlines():
        if line == ';LAYER_CHANGE':
            layer += 1
        if line.startswith(';TYPE:'):
            role = line[6:]
        if line.startswith(';WIDTH:'):
            width = float(line[7:])
        if line.startswith(';Z:'):
            height = float(line[3:])
        if re.fullmatch(r'T\d+', line):
            tool = int(line[1:])
        if not line.startswith(('G0 ', 'G1 ')):
            continue
        words = {key: float(v) for key, v in re.findall(r' ([XYE])(-?[\d.]+)', line.split(';')[0])}
        u, v = x, y
        x, y = words.get('X', x), words.get('Y', y)
        if (not 6 <= layer <= 20 or not role or 'wall' not in role.lower()
                or words.get('E', 0) <= 0 or u == x or not width or max(v, y) > 105):
            continue
        for station in (105.4, 115.4, 125.4):
            if min(u, x) <= station < max(u, x):
                offset = v+(y-v)*(station-u)/(x-u)
                if offset >= 96:
                    record = samples.setdefault((layer, station), {})
                    record.setdefault(tool, []).append((offset-width/2, offset+width/2, height))
    spans = []
    for index, paths in sorted(samples.items()):
        coat = min(paths[0])
        for filament in sorted(set(paths)-{0}):
            core = min(paths[filament])
            spans.append((index[0], index[1], filament, core[0]-coat[0], coat[1]-core[0], coat[0]-(100-(coat[2]-.08)*.5)))
    return spans

def pitch(text, mode):
    """Read nozzle moves independently of the reported pass schedule."""
    split = mode in ('plain-half', 'mixed-half')
    coat, inside = {}, {}
    z, h, x, y = 0., 0., 0., 0.
    layer, tool, role = 0, None, ''
    last_z = 0.
    for line in text.splitlines():
        if line == ';LAYER_CHANGE':
            layer += 1
        if line.startswith(';HEIGHT:'):
            h = float(line[8:])
        if line.startswith(';TYPE:'):
            role = line[6:].lower()
        if re.fullmatch(r'T\d+', line):
            tool = int(line[1:])
        if not line.startswith(('G0 ', 'G1 ')):
            continue
        xyze = {key: float(v) for key, v in re.findall(r' ([XYZE])(-?[\d.]+)', line.split(';')[0])}
        prev = (x, y)
        x, y, z = xyze.get('X', x), xyze.get('Y', y), xyze.get('Z', z)
        if (xyze.get('E', 0.) <= 0 or (x, y) == prev or 'wall' not in role or not layer
                or not (99 < x < 131 and 96 < y < 113)):
            continue
        assert z >= last_z - 0.0001, (mode, layer, tool, z, last_z)
        last_z = z
        group = coat if tool == 0 else inside
        group.setdefault(layer, set()).add((round(z, 3), round(h, 3)))
    assert coat[1] == {(.2, .2)}
    assert set(coat) == set(range(1, 27))
    for ly in range(6, 21):
        top = round(.20+(ly-1)*.16, 3)
        target = {(round(top-.08, 3), .08), (top, .08)} if split else {(top, .16)}
        assert coat[ly] == target, (mode, ly, coat[ly], target)
        if mode.startswith('mixed'):
            assert len(inside[ly]) >= 2 and max(v[1] for v in inside[ly]) < .16
        else:
            assert inside[ly] == {(top, .16)}, (mode, ly, inside[ly])
    matched = text.count('; CM_COAT_PASS ')
    assert matched == 2*sum(len(v) == 2 for v in coat.values())
    assert (matched > 0) == split
    return {'coat_passes': matched, 'coat_z_mm': sorted({v[1] for row in coat.values() for v in row}),
            'core_z_mm': sorted({v[1] for row in inside.values() for v in row})}


def check(app, template, work):
    """Validate paths rather than just metadata. Only synthetic walls are used."""
    results = {}
    for mode in ('mixed', 'draft', 'plain', 'plain-half', 'mixed-half', 'minimum-half'):
        project = work/('wedge-'+mode+'.3mf')
        fixture(project, template, mode)
        dest = work/('wedge-'+mode)
        run(app, project, dest, '--arrange', '0', '--orient', '0', '--slice', '1')
        text = (dest/'plate_1.gcode').read_text(encoding='utf8', errors='replace')
        assert text.count(';LAYER_CHANGE') == 26
        assert 'slot=1 shell_infill=100 bond=1 backing=1' in text
        assert 'slot=1 thickness_mm=0.3000' in text
        spans = section(text)
        tools = (2, 3) if mode.startswith('mixed') else (1,)
        assert {(l, x, t) for l, x, t, *_ in spans} == {
            (l, x, t) for l in range(6, 21) for x in (105.4, 115.4, 125.4) for t in tools}
        normal = [x[3]/hypot(1, .5) for x in spans]
        contact = [x[4] for x in spans]
        drift = [abs(x[5]) for x in spans]
        assert all(isfinite(v) for v in normal+contact+drift)
        assert min(normal) > .28 and max(normal) < .32, (min(normal), max(normal))
        assert min(contact) > .005 and max(contact) < .06, (min(contact), max(contact))
        assert max(drift) < .015
        instructions = [s.split(';')[0].strip() for s in text.splitlines()]
        commands = '\n'.join(s for s in instructions if s).encode()
        results[mode] = dict(pitch=pitch(text, mode), stations=len(spans), normal_mm=[round(min(normal), 5), round(max(normal), 5)],
                             overlap_xy_mm=[round(min(contact), 5), round(max(contact), 5)],
                             max_error_xy_mm=round(max(drift), 5), commands_sha256=sha256(commands).hexdigest())
        print('Verified clear coat', mode, results[mode], flush=True)
    assert results['plain']['commands_sha256'] == results['draft']['commands_sha256']
    for name in ('mixed', 'plain'):
        assert results[name]['pitch']['core_z_mm'] == results[name+'-half']['pitch']['core_z_mm']
    return results


if __name__ == '__main__':
    import sys
    import tempfile
    exe, directory = (Path(s).resolve() for s in sys.argv[1:])
    sample = directory/'portable/native/resources/calib/chromamatter/ColorWeave-Chevron30-RB.3mf'
    with tempfile.TemporaryDirectory(prefix='snorca-coat-') as temp:
        results = check(exe, sample, Path(temp))
    (directory/'artifacts/COAT_CHECK.json').write_text(json.dumps(results, indent=2)+'\n', encoding='utf8')
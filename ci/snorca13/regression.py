"""Exercise the packaged slicer on procedural test walls and its bundled weave sample."""
from collections import Counter
from itertools import combinations
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

E = ET.SubElement
MODEL = '3D/3dmodel.model'
META = 'Metadata/model_settings.config'
PROJECT = 'Metadata/project_settings.config'
SUB = 'chromamatter_sublayer'


def box(resources, part, x):
    obj = E(resources, 'object', id=str(part), type='model')
    mesh = E(obj, 'mesh')
    vertices = E(mesh, 'vertices')
    for z in (0, 4.2):
        for a, b in ((0, 0), (10, 0), (10, 12), (0, 12)):
            E(vertices, 'vertex', x=str(x+a), y=str(b), z=str(z))
    faces = E(mesh, 'triangles')
    for a, b, c in [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
                    (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]:
        E(faces, 'triangle', v1=str(a), v2=str(b), v3=str(c))


def metadata(parent, **fields):
    for k, v in fields.items():
        E(parent, 'metadata', key=k, value=str(v))


def wall(path, template, modes, width, reverse=False):
    doc = ET.Element('model', unit='millimeter', xmlns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02')
    E(doc, 'metadata', name='Application').text = 'Snapmaker_Orca-2.4.0'
    E(doc, 'metadata', name='BambuStudio:3mfVersion').text = '1'
    res = E(doc, 'resources')
    build = E(doc, 'build')
    config = ET.Element('config')
    for part in range(3*len(modes), 0, -1):
        box(res, part, 10*((part-1) % 3))
    for i, mode in enumerate(modes):
        components = E(E(res, 'object', id=str(7+i), type='model'), 'components')
        E(build, 'item', objectid=str(7+i), printable='1', transform=f'1 0 0 0 1 0 0 0 1 100 {100+i*24} 0')
        obj = E(config, 'object', id=str(7+i))
        pairs = dict(accent_core='sublayer', accent_shell='sublayer', core_shell=mode)
        setting = dict(schema=3, recipe=0, minimum_mm=0.04, order=[1, 2, 3, 4],
                       composite=dict(core_slot=3, shell_slot=4, accent_slot=2,
                                      shell_min_mm=0.2, shell_max_mm=1.0, pair_modes=pairs))
        metadata(obj, name=mode, extruder=2, chromamatter_sublayer=json.dumps(setting, separators=(',', ':')),
                 chromamatter_transparent_shell=1, chromamatter_transparent_shell_slot=1,
                 chromamatter_transparent_shell_thickness=width)
        for j in range(3):
            number = str(3*i+j+1)
            E(components, 'component', objectid=number)
            item = E(obj, 'part', id=number, subtype='normal_part')
            slot = (13-j) if reverse else 11+j
            metadata(item, name=f'Test {slot}', extruder=slot, wall_filament=slot,
                     solid_infill_filament=slot, sparse_infill_filament=slot)
    plate = E(config, 'plate')
    metadata(plate, plater_id=1, plater_name=path.stem, locked='false', filament_map_mode='Auto For Flush',
             filament_maps='1 1 1 1', gcode_file='', chromamatter_sublayer_plate_order='[1,2,3,4]')
    for i in range(len(modes)):
        metadata(E(plate, 'model_instance'), object_id=7+i, instance_id=0, identify_id=i+1)
    E(config, 'assemble')
    colors = ['#E5ECEF', '#C83238', '#15151B', '#F5F5F3']
    defs = [f'{a},{b},1,0,50,0,g,w,m2,z0,xa0,xb0,d0,o1,u{i}'
            for i, (a,b) in enumerate(combinations(range(1,5),2),1)]
    defs += [f'3,4,1,1,{n},0,g,w,m2,z0,xa0,xb0,d0,o0,u{1000+i}' for i,n in enumerate((25,50,75),1)]
    with ZipFile(template) as base, ZipFile(path, 'x', ZIP_DEFLATED) as z:
        settings = json.loads(base.read(PROJECT))
        settings.update(filament_colour=colors, filament_multi_colors=colors, layer_height='0.16',
                        initial_layer_print_height='0.20', bottom_shell_layers='7', top_shell_layers='7',
                        top_shell_thickness='1.0', wall_loops='2', line_width='0.42', outer_wall_line_width='0.42',
                        wall_generator='arachne', enable_prime_tower='1', prime_volume='15',
                        mixed_filament_definitions=';'.join(defs), sparse_infill_density='15%',
                        print_settings_id='0.16mm Standard @Snapmaker U1 (0.4 nozzle)')
        z.writestr('[Content_Types].xml', base.read('[Content_Types].xml'))
        z.writestr('_rels/.rels', '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="model" Target="/3D/3dmodel.model" '
                   'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        for name, elem in ((MODEL, doc), (META, config)):
            z.writestr(name, ET.tostring(elem, encoding='utf-8', xml_declaration=True))
        z.writestr(PROJECT, json.dumps(settings))


def snapshot(path):
    keys = (SUB, 'chromamatter_weave_wall', SUB+'_plate_order', 'chromamatter_transparent_shell',
            'chromamatter_transparent_shell_slot', 'chromamatter_transparent_shell_thickness')
    with ZipFile(path) as z:
        assert z.testzip() is None
        doc = ET.fromstring(z.read(META))
        project = json.loads(z.read(PROJECT))
        faces = sum(len(ET.fromstring(z.read(k)).findall('.//{*}triangle')) for k in z.namelist() if k.endswith('.model'))
        materials = [project[k] for k in ('filament_type', 'filament_colour', 'printer_model', 'nozzle_diameter')]
        recorded = []
        for item in [*doc.findall('object'), *doc.findall('plate')]:
            fields = {}
            for field in item.findall('metadata'):
                k, v = field.get('key'), field.get('value')
                if k in keys:
                    try:
                        fields[k] = json.loads(v)
                    except json.JSONDecodeError:
                        fields[k] = json.loads(v.replace(r'\"', '"'))
            recorded.append(fields)
        assert any(recorded) and faces > 0
        return recorded, faces, materials


def expect_markers():
    markers = Counter()
    for layer in range(23):
        for ri, n in enumerate((3,2,1),11):
            for tool, frac, elevation in ((3, n/4, n), (4, 1-n/4, 4)):
                z = (20 + 16*layer + 4*elevation) / 100
                markers[f'; CM_SUBLAYER recipe={ri} tool={tool} ratio={frac:.6f} z={z:.6f}'] += 1
    return markers


def run(app, project, out, *args):
    out.mkdir()
    cmd = [str(app), '--datadir', str(out/'profile'), '--allow-newer-file', '--outputdir',
           str(out), *args, str(project)]
    p = subprocess.run(cmd, cwd=app.parent, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       timeout=420, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if p.returncode != 0:
        raise RuntimeError(f'{project.name}: exit {p.returncode}\n'+p.stdout.decode('utf8','replace')[-1700:])


def exercise(app, template, work):
    report = dict(platform=platform.system(), machine=platform.machine(), reloads=[],
                  physical_print=False, gui_test=False)
    for name, modes, width, reverse in [
            ('comparison', ('core_shell','sublayer'), 0.2, False),
            ('reverse', ('sublayer','core_shell'), 0.2, True),
            ('core', ('core_shell',), 0.4, False),
            ('thin', ('sublayer',), 0.2, True),
            ('weave', (), 0, False)]:
        project = work/(name+'.3mf')
        if modes:
            wall(project, template, modes, width, reverse)
        else:
            project = template
        ref = snapshot(project)
        for step in ('save', 'reload'):
            dest = work/(name+'-'+step)
            run(app, project, dest, '--arrange','0','--orient','0','--export-3mf','restored.3mf')
            project = dest/'restored.3mf'
            got = snapshot(project)
            assert got == ref, (name, step, ref, got)
        if name == 'comparison':
            run(app, project, work/'slice', '--slice', '1')
            content = (work/'slice/plate_1.gcode').read_text(encoding='utf8', errors='replace')
            found = Counter(re.sub(r'object=\d+ ', '', s.strip()) for s in content.splitlines()
                            if s.startswith('; CM_SUBLAYER '))
            expected = expect_markers()
            if expected != found:
                raise ValueError((sum(found.values()), list((found-expected).items())[:3],
                                  list((expected-found).items())[:3]))
            assert 'Outer wall' in content or 'External perimeter' in content
            report['matched_sublayer_markers'] = sum(found.values())
        report['reloads'].append(name)
        print('Verified', name, ref[1], 'faces', flush=True)
    report['status'] = 'PASS'
    return report


if __name__ == '__main__':
    exe, directory = (Path(s).resolve() for s in sys.argv[1:])
    sample = directory/'portable/native/resources/calib/chromamatter/ColorWeave-Chevron30-RB.3mf'
    with tempfile.TemporaryDirectory(prefix='snorca-walls-') as working:
        result = exercise(exe, sample, Path(working))
    (directory/'artifacts/MAC_HEADLESS.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf8')
    print('Packaged CLI checks passed', result['matched_sublayer_markers'])

"""Run the packaged root worker and compare both sealed cube volumes."""
from pathlib import Path
import json
import math
import struct
import subprocess
import sys

worker, job = map(Path, sys.argv[1:])
job.mkdir(parents=True)
corners = [(0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)]
triangles = [(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),
             (1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
with (job/'source-0.mesh').open('wb') as data:
    data.write(struct.pack('<II', len(corners), len(triangles)))
    for vertex in corners:
        data.write(struct.pack('<3f', *vertex))
    for face in triangles:
        data.write(struct.pack('<3i', *face))
    data.write(struct.pack('<12i', *range(12)))
    data.write(bytes(4*12))
(job/'request.json').write_text(json.dumps(dict(operation='group_candidates',
    groups=[0,1],volume_planes=[[[0,0,1,-0.5]]])))
subprocess.run([str(worker.resolve()), str(job.resolve())], check=True, timeout=90)
result = json.loads((job/'result.json').read_bytes())
assert result == {'operation':'group_candidates', 'volume_groups':[[0,1]]}, result
volumes=[]
for label in (0,1):
    data=(job/f'volume-0-part-{label}.mesh').read_bytes()
    nv,nf=struct.unpack_from('<II',data)
    assert nv>0 and nf>0
    pts=list(struct.iter_unpack('<3f',data[8:8+nv*12]))
    fs=list(struct.iter_unpack('<3i',data[8+nv*12:8+nv*12+nf*12]))
    parents=struct.unpack_from(f'<{nf}i', data, 8+nv*12+nf*12)
    assert -1 in parents and any(0<=p<12 for p in parents)
    volume=0.
    for a,b,c in ((pts[i],pts[j],pts[k]) for i,j,k in fs):
        volume+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
    assert math.isclose(volume,0.5,abs_tol=1e-6), volume
    volumes.append(volume)
(job/'summary.json').write_text(json.dumps({'parts':2,'volumes_mm3':volumes,'passed':True})+'\n')

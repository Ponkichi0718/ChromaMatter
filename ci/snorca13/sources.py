"""Rebuild a checked, source-only Snorca CM tree from public upstream inputs."""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
import zipfile

HERE = Path(__file__).resolve().parent
BASE = 'https://github.com/Ponkichi0718/ChromaMatter/releases/download/sorca-cm-v1.2/'
UPSTREAM = 'https://codeload.github.com/Snapmaker/OrcaSlicer/tar.gz/'
CONNECT = 'https://github.com/Snapmaker/snapmaker_control/releases/download/'
VERSION = '1.3.0-beta'
DIRECTORIES = ('native/', 'helpers/', 'tools/')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def encode(data):
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=1) + '\n').encode()


def safe(root, key):
    p = PurePosixPath(key)
    require(not p.is_absolute() and '..' not in p.parts and p.as_posix() == key and
            '\\' not in key and ':' not in key and key not in ('', '.'), key)
    dest = root / key
    require(not dest.is_symlink() and dest.resolve().is_relative_to(root.resolve()), key)
    return dest


def download(cache, name, url, pin=None):
    f = safe(cache, name)
    if not f.is_file():
        temp = f.with_suffix(f.suffix + '.partial')
        subprocess.run(['curl', '--fail', '--silent', '--show-error', '--location',
                        '--retry', '4', '--retry-all-errors', '--proto', '=https',
                        '--proto-redir', '=https', '--max-time', '480', '-o', temp, url], check=True)
        temp.replace(f)
    if pin:
        require(digest(f) == pin, name)
    return f


def restore(job, cache):
    spec = json.loads((HERE/'inputs.json').read_bytes())
    require(spec['release'] == VERSION, 'Unexpected version')
    require(not job.exists(), 'Choose a new output directory')
    job.mkdir(parents=True)
    cache.mkdir(parents=True, exist_ok=True)
    table, additions, seen = {}, spec['files'], set()
    omit = set(spec['omit'])
    target = job / 'portable'
    target.mkdir()
    release = spec['publicBase']
    base = 'Snorca-CM-v1.2-source.tar.gz'
    docs = 'Snorca-CM-v1.2-macos-arm64-app.zip'
    patch = {}
    for delta in sorted((HERE/'changes').glob('*.json')):
        rows = json.loads(delta.read_bytes())
        require(not patch.keys() & rows.keys(), 'Duplicate input paths')
        patch.update(rows)
    require(set(patch) == {k for k, row in additions.items() if row['origin'] == 'text'}, 'Missing text edit')

    def write(k, body, origin):
        require(k.startswith(DIRECTORIES) and k not in table, k)
        row = dict(sha256=sha(body), bytes=len(body))
        if origin != 'base':
            require(dict(row, origin=origin) == additions[k], k)
        path = safe(target, k)
        path.parent.mkdir(exist_ok=True, parents=True)
        with path.open('xb') as out:
            out.write(body)
        if k in spec['executable']:
            path.chmod(0o755)
        table[k] = row

    def edit(k, original):
        # A string is one literal line, and a pair copies a half-open line range.
        lines = original.decode('utf-8').splitlines(keepends=True)
        out = []
        for item in patch.pop(k):
            if isinstance(item, str):
                out.append(item)
            else:
                i, j = item
                require(0 <= i < j <= len(lines), k)
                out.extend(lines[i:j])
        write(k, ''.join(out).encode(), 'text')

    print('Reading the public v1.2 release and applying source edits', flush=True)
    with tarfile.open(download(cache, base, BASE+base, release[base]), 'r|gz') as z:
        for f in z:
            if f.isdir():
                continue
            require(f.isfile() and f.name.startswith('portable/'), f.name)
            k = f.name[len('portable/'):]
            if not k.startswith(DIRECTORIES) or k in omit:
                continue
            require(k not in seen, k)
            seen.add(k)
            if k not in additions:
                write(k, z.extractfile(f).read(), 'base')
            elif k in patch:
                edit(k, z.extractfile(f).read())
    for k in sorted(patch):
        edit(k, b'')
    for k, row in additions.items():
        if row['origin'] == 'artwork':
            write(k, (HERE/'artwork'/PurePosixPath(k).name).read_bytes(), 'artwork')

    print('Verifying each selected file from Snapmaker Orca 2.4.2', flush=True)
    sha1 = spec['commit']
    upstream = download(cache, 'snapmaker-242.tar.gz', UPSTREAM+sha1)
    wanted = {'native/'+k[7:] for k, row in additions.items() if row['origin'] == 'upstream'}
    with tarfile.open(upstream, 'r|gz') as z:
        for f in z:
            k = 'native/' + f.name.partition('/')[2]
            if k in wanted:
                require(f.isfile() and f.size == additions[k]['bytes'], k)
                write(k, z.extractfile(f).read(), 'upstream')
                wanted.remove(k)
    require(not wanted, sorted(wanted)[:5])

    print('Checking the pinned Connect resources', flush=True)
    lock = json.loads((target/'native/.github/connect-bundle.lock.json').read_bytes())
    version = lock['releaseTag']
    for arch in ('windows-x64', 'macos-x64', 'macos-arm64'):
        name = 'snapmaker_control-' + version.removeprefix('v') + '-' + arch + '.zip'
        archive = download(cache, name, CONNECT+version+'/'+name, lock['sha256'][arch])
        if arch.startswith('macos-'):
            p = job / 'connect-cache'
            p.mkdir(exist_ok=True)
            shutil.copyfile(archive, p/name)
        else:
            with zipfile.ZipFile(archive) as z:
                for k, row in additions.items():
                    if row['origin'] == 'connect':
                        write(k, z.read(k.removeprefix('native/resources/')), 'connect')
    manifest = encode(table)
    require(len(table) == spec['count'] and sha(manifest) == spec['sourceManifest'], 'Source identity')
    (job/'SOURCE_FILES.json').write_bytes(manifest)

    print('Restoring documentation, notices, printer templates and UI assets from the prior public Mac ZIP', flush=True)
    with zipfile.ZipFile(download(cache, docs, BASE+docs, release[docs])) as z:
        # Printer templates ship with the binaries and are outside the compiler inputs.
        # These two pinned files are identical in all three platform packages.
        templates = {
            'ams_load.gcode': '6c124e7ebc77f03330982ecbf42ff264c6871f69f2068fe3fca9f75d85a469be',
            'ams_unload.gcode': '1f8c3a0e32f922001272bcf80bb7556ea5127aea7499182c2471bff65005e5d6',
        }
        for name, pin in templates.items():
            raw = z.read('Snorca CM.app/Contents/Resources/printers/' + name)
            require(sha(raw) == pin, name)
            p = safe(job, 'extras/resources/printers/' + name)
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes(raw)
        # These runtime images are omitted from the source archive. A missing
        # calibration result bitmap can abort construction of the main window.
        images = {
            'images/fd_calibration_manual_result.png': '37aa3d8a642eeb613fb33fec8ab4c65deb9e7d68b0b88d3e93a0c4da12b4061e',
            'images/fd_calibration_manual_result_CN.png': 'e7048c309c872c5b7a3fb8e7daf68f33991cf578ad760757c476b3284ea255d2',
            'images/fd_pattern_manual_result.png': '1b0985953ed8493dba9b94d4aa3833ba94f3f969d21d766f4be63013efff6ccc',
            'images/fd_pattern_manual_result_CN.png': 'cdc765a1f247f0f9c8e77616f66ffb6f277208960c68380706cc0b21823a6b4b',
            'images/flow_rate_calibration_coarse_result.png': 'ac92c078f5fb122779e26e9e4d61c741f174b0eddf9d85e4dd158635b3b5514a',
            'images/flow_rate_calibration_coarse_result_CN.png': 'c6de233199262908be1925ba4dff84e20b0e1788099242c6734699a8fd9f5aa8',
            'images/flow_rate_calibration_fine_result.png': '24dc624d43f1638eef9380b3162d5a25b72327aa5b3e63334be1961e81f71cae',
            'images/flow_rate_calibration_fine_result_CN.png': '8d76d5c4f92807592a0b826a0fabe063ca07ae1f2dd64946d1fccfe85ee7cdbb',
            'images/monitor_status_empty.svg': '363ca4ecdea28ed45233c7a1db0ab206bcc2c3b006b95c482741c83b7578267d',
            'images/printer_status_busy.svg': 'ac18ee2c4450a8b7e38470e5ab7d369ad566e4885cb0150dcc33121f70d8f778',
            'images/printer_status_idle.svg': '5441558805a0db55236871db41606d27b97a67d7b0ce092466540a1c46a5890b',
            'images/printer_status_lock.svg': '0e954d18b3399cfe84c3e5c8bbb10e4e9acfe744345499dc5cd6fd0c295b4575',
            'images/printer_status_offline.svg': '6cdb2f97a93faf2e5efc3a9ab76f3bc599523f49c3f51f3075d571e753a1cb1a',
        }
        for name, pin in images.items():
            raw = z.read('Snorca CM.app/Contents/Resources/' + name)
            require(sha(raw) == pin, name)
            p = safe(job, 'extras/resources/' + name)
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes(raw)
        for k, row in spec['extras'].items():
            require(k.startswith(('extras/Guide/', 'extras/Docs/', 'extras/licenses/')) or
                    k in ('extras/LICENSE.txt', 'extras/THIRD_PARTY_NOTICES.txt'), k)
            raw = z.read(row['member']) if row['member'] else (HERE/'guide-note.txt').read_bytes()
            require(len(raw) == row['bytes'] and sha(raw) == row['sha256'], k)
            p = safe(job, k)
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes(raw)
    proof = dict(version=VERSION, base_public_archive_sha256=release[base], upstream=sha1,
                 source_files=len(table), extras_files=len(spec['extras']),
                 manifest_sha256=sha(manifest), input_sha256=digest(HERE/'inputs.json'), verified=True)
    (job/'SOURCE_PROOF.json').write_bytes(encode(proof))
    subprocess.run([sys.executable, HERE/'connect.py', job], check=True)
    print('Verified', len(table), 'source files.', proof['manifest_sha256'], flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('output', type=Path)
    cli.add_argument('--cache', type=Path)
    args = cli.parse_args()
    restore(args.output.resolve(), (args.cache or args.output.parent / 'downloads').resolve())

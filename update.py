"""Run with python3 after putting new .deb files in debs/."""
import bz2, gzip, hashlib, subprocess
from pathlib import Path
from email.utils import formatdate
from email.parser import Parser
from time import time

root = Path(__file__).resolve().parent
def digest(data, algorithm):
    return hashlib.new(algorithm, data).hexdigest()

packages = []
seen = set()
for deb in sorted((root/'debs').glob('*.deb')):
    # Keep old download links working without indexing the BigBoss ID.
    if deb.name == 'OSExperience6_1.0.7-1_iphoneos-arm.deb':
        continue
    control = subprocess.check_output(['dpkg-deb', '-f', str(deb)], text=True).rstrip()
    fields = Parser().parsestr(control)
    key = tuple(fields[k] for k in ('Package','Version','Architecture'))
    if key in seen or None in key:
        raise ValueError(key)
    seen.add(key)
    data = deb.read_bytes()
    packages.append('\n'.join([control, 'Filename: '+deb.relative_to(root).as_posix(),
        'Size: '+str(len(data)), 'MD5sum: '+digest(data,'md5'),
        'SHA1: '+digest(data,'sha1'), 'SHA256: '+digest(data,'sha256')]))
if not packages:
    raise ValueError('No packages')
index = ('\n\n'.join(packages)+'\n\n').encode()
files = {'Packages':index,'Packages.gz':gzip.compress(index,mtime=0),'Packages.bz2':bz2.compress(index)}
release = ['Origin: badrob0t','Label: badrob0t','Suite: stable','Version: 1.0',
    'Codename: ios6','Architectures: iphoneos-arm','Components: main',
    'Description: OS Experience6','Date: '+formatdate(time(),usegmt=True)]
for name,data in files.items():
    (root/name).write_bytes(data)
for field,algorithm in [('MD5Sum','md5'),('SHA1','sha1'),('SHA256','sha256')]:
    release.append(field+':')
    for name,data in files.items():
        release.append(f' {digest(data,algorithm)} {len(data)} {name}')
(root/'Release').write_text('\n'.join(release)+'\n')

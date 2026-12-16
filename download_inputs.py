"""Retrieve the two pinned public inputs locally; never republish them."""
from pathlib import Path
import hashlib,json,urllib.request
R=Path(__file__).resolve().parent
for phase,info in json.loads((R/'DATA_INPUTS.json').read_text())['files'].items():
 p=R/'sources'/f'{phase}.json';p.parent.mkdir(exist_ok=True)
 if p.exists():assert hashlib.sha256(p.read_bytes()).hexdigest()==info['sha256'];continue
 body=urllib.request.urlopen(info['url'],timeout=90).read();assert len(body)==info['bytes'] and hashlib.sha256(body).hexdigest()==info['sha256'],phase
 with p.open('xb') as handle:handle.write(body)
 print('Verified pinned input',phase,len(body))

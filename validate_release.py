"""Bind every public numerical row to saved evidence and protected science."""
from pathlib import Path
import gzip,hashlib,json
R=Path(__file__).resolve().parent
read=lambda p:json.loads((R/p).read_text())
for n,h in read('SCIENCE_SEALS.json')['files'].items():assert hashlib.sha256((R/n).read_bytes()).hexdigest()==h,n
d=read('site/evidence.json');assert d['test']==read('first-results/test-summary.json') and d['dev']==read('first-results/dev-summary.json')
with gzip.open(R/'first-results/test-records.jsonl.gz','rt') as f:original=[json.loads(line) for line in f]
public=[]
for shard in d['shards']:
 p=R/'site'/shard['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==shard['sha256'];part=json.loads(p.read_text());assert part[0]['index']==shard['first'] and part[-1]['index']==shard['last'];public.extend(part)
assert public==original and len(public)==26687 and len(d['shards'])==54
assert all('input' not in r and 'output' not in r and 'transcript' not in r for r in public)
expected=json.loads((R/'site/integrity.js').read_text().removeprefix('export const evidenceHash=').strip().removesuffix(';'));assert expected==hashlib.sha256((R/'site/evidence.json').read_bytes()).hexdigest()
print(json.dumps({'passed':True,'science_seals':len(read('SCIENCE_SEALS.json')['files']),'numeric_rows_bound':26687,'numeric_shards':54,'raw_source_transcripts_in_site':False,'summaries_bound':2,'source_full_DP_validation':'first-results/independent-validation.json'}))

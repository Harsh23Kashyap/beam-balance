"""Build numerical saved-case shards; exclude all source transcript strings."""
from pathlib import Path
import gzip,json,hashlib
R=Path(__file__).resolve().parent
for n,h in json.loads((R/'SCIENCE_SEALS.json').read_text())['files'].items():assert hashlib.sha256((R/n).read_bytes()).hexdigest()==h,n
s=R/'site';(s/'cases').mkdir(parents=True,exist_ok=True)
with gzip.open(R/'first-results/test-records.jsonl.gz','rt') as f:rows=[json.loads(line) for line in f]
shards=[]
for start in range(0,len(rows),500):
 part=rows[start:start+500];p=s/'cases'/f'{start//500:03d}.json';p.write_text(json.dumps(part,separators=(',',':'))+'\n');shards.append({'path':str(p.relative_to(s)),'first':start,'last':start+len(part)-1,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
limits=['Pinned released-file census, not a speaker-population or production effect.','Exact saved whitespace tokens; the first-hypothesis WER differs from the paper table, so this is not an exact reproduction.','No source transcript, reference code, audio or model weight is republished.','No speaker, age or source-domain IDs are provided in the released rows; no such subgroups are invented.','Medoids and deduplication are established operations; this is a vote-sensitivity audit, not a new ASR architecture.','The rank-weight control is dominated by its first-rank weight and therefore equals the first candidate.','Oracles use the reference, and the compositional bound allows arbitrary token order; neither is a usable decoder.','Local reranking computes distances only: it has no audio, reference, learned corrector or predicted accuracy.']
out={'name':'Beam Balance','dev':json.loads((R/'first-results/dev-summary.json').read_text()),'test':json.loads((R/'first-results/test-summary.json').read_text()),'shards':shards,'limits':limits,'source_commit':json.loads((R/'DATA_INPUTS.json').read_text())['reference_head'],'test_input_sha256':json.loads((R/'DATA_INPUTS.json').read_text())['files']['test']['sha256'],'summary_sha256':hashlib.sha256((R/'first-results/test-summary.json').read_bytes()).hexdigest()}
p=s/'evidence.json';p.write_text(json.dumps(out,separators=(',',':'))+'\n');(s/'integrity.js').write_text('export const evidenceHash='+json.dumps(hashlib.sha256(p.read_bytes()).hexdigest())+';\n');print(json.dumps({'cases':len(rows),'shards':len(shards),'site_bytes':sum(p.stat().st_size for p in s.rglob('*') if p.is_file())}))

"""Run one complete frozen census; save numeric evidence without transcript text."""
from pathlib import Path
import gzip,hashlib,json,sys,time,platform,traceback
from methods import select,distance,repeat_count,compositional_missing
from aggregate import summarize
R=Path(__file__).resolve().parent

def validate(row):
 assert isinstance(row,dict) and set(row)=={'input','output'}
 assert isinstance(row['output'],str) and row['output'].split(),'Empty reference'
 assert isinstance(row['input'],list) and len(row['input'])==5
 assert all(isinstance(v,str) and v.split() for v in row['input']),'Empty candidate'

def main(out):
 out.mkdir(exist_ok=False)
 freeze=json.loads((R/'FREEZE.json').read_text())
 for n,h in freeze['files'].items():assert hashlib.sha256((R/n).read_bytes()).hexdigest()==h,n
 (out/'started.json').write_text(json.dumps({'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'python':sys.version,'platform':platform.platform()},indent=2)+'\n')
 source=json.loads((R/'DATA_INPUTS.json').read_text());summaries={}
 for phase,expected in [('dev',21397),('test',26687)]:
  raw=(R/'sources'/f'{phase}.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==source['files'][phase]['sha256'];inputs=json.loads(raw);assert len(inputs)==expected;records=[]
  with gzip.open(out/f'{phase}-records.jsonl.gz','wt',encoding='utf-8',newline='\n') as f:
   for i,row in enumerate(inputs):
    validate(row);candidates=[tuple(s.split()) for s in row['input']];reference=tuple(row['output'].split());matrix,unique,scores,choices=select(candidates)
    record={'phase':phase,'index':i,'source_row_sha256':hashlib.sha256(json.dumps(row,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),'candidate_lengths':[len(c) for c in candidates],'candidate_repeats':[repeat_count(c) for c in candidates],'reference_repeats':repeat_count(reference),'reference_words':len(reference),'distance_matrix':matrix,'unique_indices':unique,'scores':scores,'choices':choices,'reference_edits':[distance(reference,c) for c in candidates],'compositional_missing':compositional_missing(reference,candidates)}
    records.append(record);f.write(json.dumps(record,separators=(',',':'))+'\n')
    if (i+1)%1000==0:print(json.dumps({'event':'records_complete','phase':phase,'count':i+1}),flush=True)
  summaries[phase]=summarize(records)
  (out/f'{phase}-summary.json').write_text(json.dumps(summaries[phase],indent=2)+'\n')
 names=['started.json','dev-records.jsonl.gz','test-records.jsonl.gz','dev-summary.json','test-summary.json']
 (out/'terminal.json').write_text(json.dumps({'state':'complete','dev_rows':21397,'test_rows':26687,'finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'files':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in names}},indent=2)+'\n')

if __name__=='__main__':
 out=Path(sys.argv[1])
 try:main(out)
 except Exception:
  if out.exists() and not (out/'FIRST_FAILURE.txt').exists():(out/'FIRST_FAILURE.txt').write_text(traceback.format_exc())
  raise

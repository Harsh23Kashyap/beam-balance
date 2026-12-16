"""Independent full-matrix edit checks and integer selection arithmetic."""
from pathlib import Path
from collections import Counter
import gzip,hashlib,json,sys
R=Path(__file__).resolve().parent

def independent_edit(a,b):
 # Full matrix and opposite loop orientation; does not call the runner's row DP.
 grid=[[0]*(len(a)+1) for _ in range(len(b)+1)]
 for x in range(len(a)+1):grid[0][x]=x
 for y in range(len(b)+1):grid[y][0]=y
 for y in range(1,len(b)+1):
  for x in range(1,len(a)+1):
   grid[y][x]=min(grid[y-1][x]+1,grid[y][x-1]+1,grid[y-1][x-1]+int(a[x-1]!=b[y-1]))
 return grid[-1][-1]

def verify_record(source,r):
 hyps=[tuple(s.split()) for s in source['input']];ref=tuple(source['output'].split());assert len(hyps)==5 and ref
 assert r['source_row_sha256']==hashlib.sha256(json.dumps(source,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
 matrix=[[independent_edit(a,b) for b in hyps] for a in hyps];assert matrix==r['distance_matrix']
 unique=[];seen=set()
 for i,h in enumerate(hyps):
  if h not in seen:unique.append(i);seen.add(h)
 assert unique==r['unique_indices']
 assert [len(h) for h in hyps]==r['candidate_lengths'] and len(ref)==r['reference_words']
 assert [sum(h[i]==h[i-1] for i in range(1,len(h))) for h in hyps]==r['candidate_repeats']
 assert sum(ref[i]==ref[i-1] for i in range(1,len(ref)))==r['reference_repeats']
 assert [independent_edit(h,ref) for h in hyps]==r['reference_edits']
 for arm,columns,weights in [('multiset_medoid',list(range(5)),[1]*5),('distinct_medoid',unique,[1]*len(unique)),('rank_weighted_medoid',list(range(5)),[16,8,4,2,1])]:
  scores=[sum(matrix[i][j]*w for j,w in zip(columns,weights)) for i in range(5)];assert scores==r['scores'][arm];assert min((s,i) for i,s in enumerate(scores))[1]==r['choices'][arm]
 assert r['choices']['first']==0
 available=Counter(token for h in hyps for token in h);required=Counter(ref);missing=sum(max(n-available[t],0) for t,n in required.items());assert missing==r['compositional_missing']
 return True

def verify_all(out):
 terminal=json.loads((out/'terminal.json').read_text());assert terminal['state']=='complete';inputs=json.loads((R/'DATA_INPUTS.json').read_text());total=0
 for n,h in terminal['files'].items():assert hashlib.sha256((out/n).read_bytes()).hexdigest()==h,n
 for phase,expected in [('dev',21397),('test',26687)]:
  raw=(R/'sources'/f'{phase}.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==inputs['files'][phase]['sha256'];source=json.loads(raw);assert len(source)==expected
  rows=[]
  with gzip.open(out/f'{phase}-records.jsonl.gz','rt') as handle:
   for i,line in enumerate(handle):
    row=json.loads(line);assert row['phase']==phase and row['index']==i;verify_record(source[i],row);rows.append(row)
    if (i+1)%1000==0:print(json.dumps({'verified':i+1,'phase':phase}),flush=True)
  assert len(rows)==expected
  summary=json.loads((out/f'{phase}-summary.json').read_text());allstats=summary['overall'];words=sum(r['reference_words'] for r in rows);assert words==allstats['reference_words'] and allstats['rows']==expected
  for arm in ['first','multiset_medoid','distinct_medoid','rank_weighted_medoid']:
   errors=sum(r['reference_edits'][r['choices'][arm]] for r in rows);assert errors==allstats['arms'][arm]['edit_count'];assert abs(100*errors/words-allstats['arms'][arm]['corpus_wer_percent'])<1e-12
  for control in ['first','multiset_medoid']:
   diffs=[r['reference_edits'][r['choices']['distinct_medoid']]-r['reference_edits'][r['choices'][control]] for r in rows];p=allstats['comparisons'][control];assert sum(diffs)==p['edit_difference'];assert [sum(d<0 for d in diffs),sum(d>0 for d in diffs),sum(d==0 for d in diffs)]==[p['gains'],p['losses'],p['ties']]
  oracle=summary['oracles'];assert sum(min(r['reference_edits']) for r in rows)==oracle['nbest_edit_count'];assert sum(r['compositional_missing'] for r in rows)==oracle['compositional_all_records']['missing_tokens'];assert sum(r['compositional_missing']==r['reference_words'] for r in rows)==oracle['zero_overlap_rows'];total+=expected
 return {'passed':True,'rows_checked':total,'distance_matrices_checked':total,'reference_blind_runner_imported':False,'scope':'Independent full-matrix edit DP, choices, repeats, oracle counts and integer primary aggregates. No source audio, learned corrector, speaker inference or paper-table reproduction.'}

if __name__=='__main__':
 out=Path(sys.argv[1]);receipt=verify_all(out);p=out/'independent-validation.json';assert not p.exists();p.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))

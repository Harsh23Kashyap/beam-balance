"""Authored arithmetic and failure checks, never released CHSER outcomes."""
from pathlib import Path
from itertools import product
import hashlib,json,time
from methods import distance,select,repeat_count,compositional_missing
from verify import independent_edit,verify_record
from aggregate import stats,summarize
from study import validate
R=Path(__file__).resolve().parent
strings=[tuple(p) for length in range(5) for p in product(('a','b'),repeat=length)]
for a in strings:
 for b in strings:assert distance(a,b)==independent_edit(a,b)
choices_examined=0;duplicate_changes=0
for values in product(range(6),repeat=5):
 candidates=[strings[v+1] for v in values];matrix,unique,scores,choices=select(candidates)
 assert choices['first']==0
 for arm in scores:assert choices[arm]==min(range(5),key=lambda i:(scores[arm][i],i))
 if choices['multiset_medoid']!=choices['distinct_medoid']:duplicate_changes+=1
 choices_examined+=1
assert duplicate_changes>0
source={'input':['a a','a','a','b','b'],'output':'a a'};c=[tuple(s.split()) for s in source['input']];ref=tuple(source['output'].split());matrix,unique,scores,choices=select(c)
r={'source_row_sha256':hashlib.sha256(json.dumps(source,ensure_ascii=False,separators=(',',':')).encode()).hexdigest(),'distance_matrix':matrix,'unique_indices':unique,'scores':scores,'choices':choices,'candidate_lengths':list(map(len,c)),'candidate_repeats':[repeat_count(h) for h in c],'reference_repeats':1,'reference_words':2,'reference_edits':[distance(ref,h) for h in c],'compositional_missing':compositional_missing(ref,c)}
assert verify_record(source,r)
r['distance_matrix'][0][1]+=1
try:verify_record(source,r)
except AssertionError:pass
else:raise AssertionError('Tampered numeric distance accepted')
assert compositional_missing(('z','z'),c)==2
fake=[{'reference_words':2,'reference_edits':[1,0,1,1,1],'choices':{'first':0,'multiset_medoid':0,'distinct_medoid':1,'rank_weighted_medoid':0},'unique_indices':[0,1],'compositional_missing':0},{'reference_words':8,'reference_edits':[8]*5,'choices':{'first':0,'multiset_medoid':0,'distinct_medoid':0,'rank_weighted_medoid':0},'unique_indices':[0],'compositional_missing':8}]
s=summarize(fake);assert s['overall']['comparisons']['multiset_medoid']['wer_difference_pp']==-10
assert s['oracles']['compositional_all_records']['wer_percent']==80 and s['oracles']['source_code_like_nonempty_filter']['wer_percent']==0 and s['oracles']['zero_overlap_rows']==1
for bad in [{'input':['a']*5,'output':''},{'input':['a']*4,'output':'a'},{'input':['a']*4+[''],'output':'a'}]:
 try:validate(bad)
 except AssertionError:pass
 else:raise AssertionError('Malformed fixture accepted')
start=time.perf_counter()
for i in range(1000):select([tuple(('word'+str(j+offset+i%3)) for j in range(20)) for offset in range(5)])
receipt={'passed':True,'authored_distance_pairs':len(strings)**2,'authored_candidate_lists':choices_examined,'duplicate_choice_changes':duplicate_changes,'tampered_numeric_distance_rejected':True,'oracle_zero_overlap_denominator_checked':True,'malformed_inputs_rejected':3,'authored_resource_rows':1000,'authored_resource_seconds':time.perf_counter()-start,'released_source_outcomes_computed':False}
(R/'qa/fixtures.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))

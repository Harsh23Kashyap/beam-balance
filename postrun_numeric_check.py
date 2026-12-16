"""Independent cohort and denominator arithmetic over already checked saved rows."""
from pathlib import Path
from decimal import Decimal,getcontext
import gzip,json
getcontext().prec=45
R=Path(__file__).resolve().parent
ARMS=['first','multiset_medoid','distinct_medoid','rank_weighted_medoid']

def check_group(rows,summary):
 assert len(rows)==summary['rows'];words=sum(r['reference_words'] for r in rows);assert words==summary['reference_words']
 if not rows:assert not summary['arms'];return
 for arm in ARMS:
  values=[r['reference_edits'][r['choices'][arm]] for r in rows];s=summary['arms'][arm]
  assert sum(values)==s['edit_count'] and sum(v==0 for v in values)==s['exact_match_rows']
  assert abs(Decimal(100)*sum(values)/words-Decimal(str(s['corpus_wer_percent'])))<Decimal('1e-10')
  rate=sum(Decimal(v)/r['reference_words'] for v,r in zip(values,rows))/len(rows)
  assert abs(rate-Decimal(str(s['mean_utterance_error_rate'])))<Decimal('1e-10')
 for arm in ['first','multiset_medoid']:
  differences=[r['reference_edits'][r['choices']['distinct_medoid']]-r['reference_edits'][r['choices'][arm]] for r in rows];s=summary['comparisons'][arm]
  assert sum(differences)==s['edit_difference'];assert abs(Decimal(100)*sum(differences)/words-Decimal(str(s['wer_difference_pp'])))<Decimal('1e-10')
  assert [sum(v<0 for v in differences),sum(v>0 for v in differences),sum(v==0 for v in differences)]==[s['gains'],s['losses'],s['ties']]
  assert sum(r['choices'][arm]!=r['choices']['distinct_medoid'] for r in rows)==s['changed_index']

def main():
 checked=0
 for phase in ['dev','test']:
  with gzip.open(R/'first-results'/f'{phase}-records.jsonl.gz','rt') as f:rows=[json.loads(line) for line in f]
  s=json.loads((R/'first-results'/f'{phase}-summary.json').read_text());check_group(rows,s['overall']);check_group([r for r in rows if len(r['unique_indices'])<5],s['duplicate_rows']);check_group([r for r in rows if len(r['unique_indices'])==5],s['unique_only_rows'])
  for k in range(1,6):check_group([r for r in rows if len(r['unique_indices'])==k],s['unique_count_bins'][str(k)])
  oracle=s['oracles']
  for name,group in [('compositional_all_records',rows),('source_code_like_nonempty_filter',[r for r in rows if r['compositional_missing']<r['reference_words']])]:
   q=oracle[name];assert q['rows']==len(group);words=sum(r['reference_words'] for r in group);missing=sum(r['compositional_missing'] for r in group);assert words==q['reference_words'] and missing==q['missing_tokens'];assert abs(Decimal(100)*missing/words-Decimal(str(q['wer_percent'])))<Decimal('1e-10')
  for r in rows:
   # Strictly dominant first-rank weight is a structural control, not an independent competitive system.
   assert r['reference_edits'][r['choices']['first']]==r['reference_edits'][r['choices']['rank_weighted_medoid']]
   if len(r['unique_indices'])==5:assert r['choices']['distinct_medoid']==r['choices']['multiset_medoid']
  checked+=len(rows)
 return {'passed':True,'rows':checked,'cohort_summaries_checked':16,'arithmetic':'Decimal45 independent from original aggregate.py','unique_only_selection_identity_checked':True,'dominant_rank_weight_control_equals_first_checked':True,'filtered_and_full_oracle_denominators_checked':True}
if __name__=='__main__':
 result=main();p=R/'qa/postrun-numeric-check.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

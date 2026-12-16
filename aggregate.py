"""Aggregate all registered numerical records without excluding hard cases."""
from collections import defaultdict
ARMS=('first','multiset_medoid','distinct_medoid','rank_weighted_medoid')

def stats(rows):
 n=len(rows);words=sum(r['reference_words'] for r in rows)
 if not n:return {'rows':0,'reference_words':0,'arms':{},'comparisons':{}}
 arms={}
 for arm in ARMS:
  errors=[r['reference_edits'][r['choices'][arm]] for r in rows];arms[arm]={'edit_count':sum(errors),'corpus_wer_percent':100*sum(errors)/words,'mean_utterance_error_rate':sum(e/r['reference_words'] for e,r in zip(errors,rows))/n,'exact_match_rows':sum(e==0 for e in errors)}
 comparisons={}
 for control in ['first','multiset_medoid']:
  values=[r['reference_edits'][r['choices']['distinct_medoid']]-r['reference_edits'][r['choices'][control]] for r in rows]
  comparisons[control]={'edit_difference':sum(values),'wer_difference_pp':100*sum(values)/words,'gains':sum(v<0 for v in values),'losses':sum(v>0 for v in values),'ties':sum(v==0 for v in values),'changed_index':sum(r['choices']['distinct_medoid']!=r['choices'][control] for r in rows)}
 return {'rows':n,'reference_words':words,'arms':arms,'comparisons':comparisons}

def summarize(rows):
 base=stats(rows);filtered=[r for r in rows if r['compositional_missing']<r['reference_words']];allmissing=sum(r['compositional_missing'] for r in rows);filteredmissing=sum(r['compositional_missing'] for r in filtered);fw=sum(r['reference_words'] for r in filtered)
 return {'overall':base,'duplicate_rows':stats([r for r in rows if len(r['unique_indices'])<5]),'unique_only_rows':stats([r for r in rows if len(r['unique_indices'])==5]),'unique_count_bins':{str(k):stats([r for r in rows if len(r['unique_indices'])==k]) for k in range(1,6)},'oracles':{'nbest_edit_count':sum(min(r['reference_edits']) for r in rows),'nbest_wer_percent':100*sum(min(r['reference_edits']) for r in rows)/base['reference_words'],'compositional_all_records':{'rows':len(rows),'reference_words':base['reference_words'],'missing_tokens':allmissing,'wer_percent':100*allmissing/base['reference_words']},'source_code_like_nonempty_filter':{'rows':len(filtered),'reference_words':fw,'missing_tokens':filteredmissing,'wer_percent':100*filteredmissing/fw if fw else None},'zero_overlap_rows':len(rows)-len(filtered),'scope':'Reference-aware, order-free union-multiset oracle; not an implemented speech decoder or proof of paper methodology.'}}

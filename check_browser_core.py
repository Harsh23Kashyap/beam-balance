"""Check browser reranking arithmetic against frozen authored Python contracts."""
from pathlib import Path
from itertools import product
import json,subprocess,tempfile
from methods import select
R=Path(__file__).resolve().parent
cases=[]
for values in product(range(4),repeat=5):
 lines=['a','a a','a b','b'];chosen=[lines[i] for i in values];matrix,unique,scores,choices=select([tuple(v.split()) for v in chosen]);cases.append({'lines':chosen,'expected':{'matrix':matrix,'unique':unique,'scores':scores,'choices':choices}})
with tempfile.TemporaryDirectory() as directory:
 p=Path(directory)/'fixtures.json';p.write_text(json.dumps(cases))
 script="import{readFileSync}from'node:fs';import{calculate}from'"+(R/'site/core.js').as_uri()+"';const rows=JSON.parse(readFileSync(process.argv[1],'utf8'));for(const r of rows){const actual=calculate(r.lines);if(JSON.stringify(actual)!==JSON.stringify(r.expected))throw Error('Core differs');}for(const bad of [['','','','',''],['a'],Array(5).fill('a '.repeat(201))]){let rejected=false;try{calculate(bad)}catch{rejected=true}if(!rejected)throw Error('Malformed input accepted');}console.log(JSON.stringify({passed:true,authored_candidate_lists:rows.length,invalid_inputs_rejected:3,released_source_outcomes_used:false}));"
 output=subprocess.check_output(['node','--input-type=module','-e',script,str(p)],text=True);(R/'qa/browser-core-check.json').write_text(output);print(output,end='')

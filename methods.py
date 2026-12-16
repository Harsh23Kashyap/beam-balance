"""Reference-blind choices over saved candidate token sequences."""
from collections import Counter
ARMS=('first','multiset_medoid','distinct_medoid','rank_weighted_medoid')

def distance(a,b):
 previous=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  current=[i]
  for j,y in enumerate(b,1):current.append(min(previous[j]+1,current[j-1]+1,previous[j-1]+(x!=y)))
  previous=current
 return previous[-1]

def select(candidates):
 n=len(candidates);matrix=[[0]*n for _ in range(n)]
 for i in range(n):
  for j in range(i):matrix[i][j]=matrix[j][i]=distance(candidates[i],candidates[j])
 unique=[]
 for i,c in enumerate(candidates):
  if c not in [candidates[j] for j in unique]:unique.append(i)
 scores={'multiset_medoid':[sum(row) for row in matrix],'distinct_medoid':[sum(row[j] for j in unique) for row in matrix],'rank_weighted_medoid':[sum(v*w for v,w in zip(row,[16,8,4,2,1])) for row in matrix]}
 choices={'first':0,**{arm:min(range(n),key=lambda i:(score[i],i)) for arm,score in scores.items()}}
 return matrix,unique,scores,choices

def repeat_count(tokens):return sum(a==b for a,b in zip(tokens,tokens[1:]))

def compositional_missing(reference,candidates):
 stock=Counter(t for c in candidates for t in c);matched=0
 for token in reference:
  if stock[token]>0:stock[token]-=1;matched+=1
 return len(reference)-matched

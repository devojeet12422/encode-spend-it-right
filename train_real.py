#!/usr/bin/env python3
"""Train Influencer Intel on REAL public posts (CC0 dataset, anonymised).

Source: mukhopadhyay/youtubers-saying-things (CC0 1.0), 2,515 YouTube videos,
91 channels, collected ~Feb 2022. Names/titles/transcripts dropped; creators
renamed Creator NN. Views/subscribers are rounded public counts (e.g. 13M).
Features use only pre-post info: log subscribers, creator's prior-post mean
log views (expanding), prior post count, video length, title words, manual
captions flag, primary category one-hot. No engagement/fake-risk invented.
Temporal split per creator: first 70% train, last 30% test (oldest first by
relative release age in source; coarse). 80% range calibrated on TRAIN
residuals, coverage measured on test.
Outputs: metrics.json, creators_real.json, llm_sample_features.csv,
llm_sample_key.csv (actuals, kept separate for blind LLM guessing).
"""
import csv, json, math, statistics
from collections import defaultdict, Counter

rows=list(csv.DictReader(open("real_posts.csv")))
for r in rows:
    for k in ("followers","views","post_index","cc","title_words"): r[k]=int(float(r[k]))
    r["length_min"]=float(r["length_min"]); r["cat"]=r["category"].split(",")[0].strip()
by=defaultdict(list)
for r in rows: by[r["creator"]].append(r)
cats=sorted(Counter(r["cat"] for r in rows).keys())

def feats(r, prior_mean, prior_n):
    x=[1.0, math.log10(r["followers"]), prior_mean, min(prior_n,20)/20,
       math.log10(1+r["length_min"]), r["title_words"]/10, r["cc"]]
    return x+[1.0 if r["cat"]==c else 0.0 for c in cats]

def ridge(data, lam=2.0):
    d=len(data[0][0]); A=[[0.0]*d for _ in range(d)]; b=[0.0]*d
    for x,y in data:
        for i in range(d):
            b[i]+=x[i]*y
            for j in range(d): A[i][j]+=x[i]*x[j]
    for i in range(1,d): A[i][i]+=lam
    for i in range(d):
        p=A[i][i]; A[i]=[v/p for v in A[i]]; b[i]/=p
        for k in range(d):
            if k!=i:
                f=A[k][i]; A[k]=[a-f*c for a,c in zip(A[k],A[i])]; b[k]-=f*b[i]
    return b

train=[]; test=[]  # (x,y,row,recent_avg_log)
for creator,lst in by.items():
    lst=sorted(lst,key=lambda r:r["post_index"]); cut=int(len(lst)*0.7)
    logs=[math.log10(r["views"]) for r in lst]
    for i,r in enumerate(lst):
        if i==0: continue
        prior=logs[:i]; pm=sum(prior[-4:])/len(prior[-4:])
        item=(feats(r,pm,i), logs[i], r, sum(prior[-4:])/len(prior[-4:]))
        (train if i<cut else test).append(item)
w=ridge([(x,y) for x,y,_,_ in train])
pred=lambda x: sum(a*b for a,b in zip(x,w))
blend=lambda x,recent:(pred(x)+recent)/2
tr_resid=sorted(abs(blend(x,recent)-y) for x,y,_,recent in train)
q80=tr_resid[int(len(tr_resid)*0.8)]
mae=sum(abs(pred(x)-y) for x,y,_,_ in test)/len(test)
blend_mae=sum(abs(blend(x,recent)-y) for x,y,_,recent in test)/len(test)
base=sum(abs(recent-y) for _,y,_,recent in test)/len(test)
cover=sum(1 for x,y,_,recent in test if abs(blend(x,recent)-y)<=q80)/len(test)
# failures: worst creators by test MAE
per=defaultdict(list)
for x,y,r,_ in test: per[r["creator"]].append(abs(blend(x,_)-y))
worst=sorted(((sum(v)/len(v),k,len(v)) for k,v in per.items()),reverse=True)[:5]
metrics=dict(creators=len(by),rows=len(rows),train=len(train),test=len(test),
  model_mae=round(mae,3),blend_mae=round(blend_mae,3),baseline_mae=round(base,3),q80=round(q80,3),
  coverage_pct=round(cover*100),weights=[round(v,4) for v in w],categories=cats,
  worst_creators=[{"creator":k,"mae":round(m,3),"test_posts":n} for m,k,n in worst])
json.dump(metrics,open("metrics.json","w"),indent=2)
print(json.dumps({k:v for k,v in metrics.items() if k!="weights"},indent=2))

# creator aggregates for app + plan test (simulated price disclosed)
creators=[]
for creator,lst in sorted(by.items()):
    lst=sorted(lst,key=lambda r:r["post_index"]); logs=[math.log10(r["views"]) for r in lst]
    cut=int(len(lst)*0.7); older=lst[:cut]; newer=lst[cut:]
    med=lambda a: statistics.median(a)
    trend=med([r["views"] for r in newer])/max(1,med([r["views"] for r in older]))
    q=statistics.quantiles(logs,n=4); iqr=q[2]-q[0]
    last=dict(lst[-1]); pm=sum(logs[-4:])/len(logs[-4:])
    pv=10**blend(feats(last,pm,len(lst)),pm)
    price=max(8000,round(pv*0.10/500)*500)  # SIMULATED Rs0.10/predicted (Rs100 CPM demo rate card) view, no cap
    creators.append(dict(id=creator,category=Counter(r["cat"] for r in lst).most_common(1)[0][0],
      followers=lst[-1]["followers"],posts=len(lst),median_views=int(med([r["views"] for r in lst])),
      trend=round(max(0.3,min(3.0,trend)),2),volatility=round(iqr,2),
      views_per_follower=round(med([r["views"] for r in lst])/lst[-1]["followers"],3),
      pred_views=int(pv),low=int(pv/10**q80),high=int(pv*10**q80),price=int(price),
      actual_next=int(sum(r["views"] for r in newer)/len(newer))))
json.dump(creators,open("creators_real.json","w"),indent=2)

# blind LLM sample: every Nth test row, features only
sample=test[::max(1,len(test)//30)][:30]
with open("llm_sample_features.csv","w",newline="") as f:
    wr=csv.writer(f); wr.writerow(["n","followers","prior_mean_views","category","length_min","title_words","manual_captions"])
    for i,(x,y,r,recent) in enumerate(sample,1):
        wr.writerow([i,r["followers"],int(10**x[2]),r["cat"],r["length_min"],r["title_words"],r["cc"]])
with open("llm_sample_key.csv","w",newline="") as f:
    wr=csv.writer(f); wr.writerow(["n","actual_views","model_pred_views","recent_avg_views"])
    for i,(x,y,r,recent) in enumerate(sample,1):
        wr.writerow([i,int(10**y),int(10**blend(x,recent)),int(10**recent)])
print("creators_real.json",len(creators),"llm sample",len(sample))

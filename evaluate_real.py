#!/usr/bin/env python3
"""Plan test on real creators + LLM-guessing baseline scoring.
Prices are SIMULATED (Rs0.10/predicted view, no cap; mega-creators priced out of Rs10L budget) - disclosed.
Actual views are real later-post averages from the CC0 dataset."""
import csv, json, math
creators=json.load(open("creators_real.json")); m=json.load(open("metrics.json"))
for c in creators:
    c["veto"]=c["volatility"]>1.0 or c["views_per_follower"]>3 or c["views_per_follower"]<0.02
    fit=1.6 if c["category"]=="Tech" else (0.95 if c["category"] in ("Science","Informative","Blog") else 0.7)
    c["score"]=(c["pred_views"]/c["price"])*min(c["trend"],1.5)*(1-min(c["volatility"],1)*0.3)*fit
def fund(ranked,budget=1000000,apply_veto=True):
    spent=0; picks=[]
    for c in ranked:
        if apply_veto and c["veto"]: continue
        posts=2 if c["price"]*2<=budget*0.2 else 1
        cost=c["price"]*posts
        if spent+cost<=budget*0.92 and cost<=budget*0.2:
            picks.append((c,posts,cost)); spent+=cost
        if len(picks)>=14: break
    return picks,spent
funded,spent=fund(sorted(creators,key=lambda c:-c["score"]))
base,bspent=fund(sorted(creators,key=lambda c:-c["followers"]),apply_veto=False)
tot=lambda p: sum(c["actual_next"]*n for c,n,_ in p)
plan=dict(budget=1000000,funded_creators=len(funded),funded_spend=spent,funded_actual_views=tot(funded),
  funded_views_per_rupee=round(tot(funded)/spent,2),
  most_followed_creators=len(base),most_followed_spend=bspent,most_followed_actual_views=tot(base),
  most_followed_views_per_rupee=round(tot(base)/bspent,2),
  funded=[f'{c["id"]} x{n}' for c,n,_ in funded],vetoed=sum(1 for c in creators if c["veto"]))
print(json.dumps(plan,indent=2))
# LLM baseline
key={int(r["n"]):r for r in csv.DictReader(open("llm_sample_key.csv"))}
guesses={int(r["n"]):int(r["llm_guess_views"]) for r in csv.DictReader(open("llm_guesses.csv"))}
def mae(fn): return round(sum(abs(math.log10(fn(n))-math.log10(int(key[n]["actual_views"]))) for n in key)/len(key),3)
llm=dict(sample=len(key),llm_mae=mae(lambda n:guesses[n]),
  blend_mae_on_sample=mae(lambda n:int(key[n]["model_pred_views"])),
  recent_mae_on_sample=mae(lambda n:int(key[n]["recent_avg_views"])),
  method="LLM (Muse) guessed views from features only (followers, prior mean views, category, length, title words, captions); actuals in separate key file, unseen at guess time")
print(json.dumps(llm,indent=2))
json.dump(dict(plan=plan,llm_baseline=llm),open("evaluation.json","w"),indent=2)

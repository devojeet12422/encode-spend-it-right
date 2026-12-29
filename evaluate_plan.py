#!/usr/bin/env python3
"""Plan test: funded picks vs most-followed at same budget, scored on later posts (synthetic demo)."""
import json, math
creators=json.load(open("demo_creators.json"))
w=[-0.6991,0.972,0.0886,0.0611,0.1461,-0.2419,0.0679]
for c in creators:
    x=[1,math.log10(c["followers"]),c["eng"],c["trend"],1,c["fake"],1]
    c["pred"]=10**sum(a*b for a,b in zip(x,w))
    c["actual_next"]=sum(p["views"] for p in c["posts"][10:])/4
    fit=1.6 if c["niche"]=="skincare" else (0.95 if c["niche"] in("fashion","comedy","study") else 0.7)
    lang=1.25 if c["lang"]=="Hinglish" else 0.8
    c["veto"]=c["fake"]>0.42 or c["safety"]<0.62
    c["score"]=(c["pred"]/c["price"])*c["trend"]*(1-c["fake"])*c["safety"]*fit*lang
def fund(ranked,budget=1000000):
    spent=0; picks=[]
    for c in ranked:
        if c.get("veto") and ranked is scored: continue
        posts=3 if picks and len(picks)<5 else 2
        cost=c["price"]*posts
        if spent+cost<=budget*0.92 and cost<=budget*0.2:
            picks.append((c,posts,cost)); spent+=cost
        if len(picks)>=14: break
    return picks,spent
scored=sorted(creators,key=lambda c:-c["score"])[:25]
funded,spent=fund(scored)
# most-followed baseline, same budget rules, no veto/fit
by_fol=sorted(creators,key=lambda c:-c["followers"])
base=[]; bspent=0
for c in by_fol:
    posts=3 if len(base)<5 else 2; cost=c["price"]*posts
    if bspent+cost<=920000 and cost<=200000:
        base.append((c,posts,cost)); bspent+=cost
    if len(base)>=14: break
def totals(picks): return sum(c["actual_next"]*n for c,n,_ in picks)
print(f"Funded plan: {len(funded)} creators, spend Rs{spent:,}, actual later-post views {totals(funded):,.0f}")
print(f"Most-followed: {len(base)} creators, spend Rs{bspent:,}, actual later-post views {totals(base):,.0f}")
print("Funded:",", ".join(f'{c["id"]} x{n}' for c,n,_ in funded))
print("NOTE: synthetic demo data only - rerun on real public posts before claiming.")

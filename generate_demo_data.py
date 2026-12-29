#!/usr/bin/env python3
"""Reproduce the labelled synthetic demo dataset used by index.html (seed 42)."""
import csv, json, math
seed=42
def rnd():
    global seed; seed=(seed*1103515245+12345)%2147483648; return seed/2147483648
niches=[("skincare","Sunscreen routines"),("skincare","Budget beauty"),("fitness","Home workouts"),("food","Hostel food hacks"),("tech","Student gadgets"),("fashion","College fashion"),("study","Study motivation"),("comedy","Campus comedy"),("travel","Budget travel"),("finance","Student money")]
langs=["Hinglish","Hindi","English","Hinglish","English"]
creators=[]
for i in range(48):
    n=niches[i%len(niches)]; fol=round(40000*(1.16**(i%24))*(0.7+rnd()*0.8))
    eng=round(2+rnd()*7,1); trend=round(0.75+rnd()*0.9,2); fake=round(rnd()*0.55,2); safety=round(0.55+rnd()*0.45,2)
    price=round((fol*eng/105)*(0.7+rnd()*0.7)/500)*500
    posts=[]
    for p in range(14):
        tutorial=1 if rnd()>0.55 else 0
        base=fol*(eng/100)*9*(1.35 if tutorial else 1)*(0.75+trend*0.3)*(1-fake*0.45)
        posts.append({"t":p,"tutorial":tutorial,"views":round(base*(0.65+rnd()*0.8)*(1+p*0.012))})
    creators.append(dict(id=f"Creator {i+1:02d}",niche=n[0],topic=n[1],followers=fol,eng=eng,trend=trend,fake=fake,safety=safety,price=max(8000,price),lang=langs[i%len(langs)],posts=posts))
with open("demo_posts.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["creator","followers","engagement_rate","trend","tutorial","fake_risk","post_index","views"])
    for c in creators:
        for p in c["posts"]: w.writerow([c["id"],c["followers"],c["eng"],c["trend"],p["tutorial"],c["fake"],p["t"],p["views"]])
json.dump(creators,open("demo_creators.json","w"),indent=1)
print(f"{len(creators)} synthetic creators, {sum(len(c['posts']) for c in creators)} posts -> demo_posts.csv")

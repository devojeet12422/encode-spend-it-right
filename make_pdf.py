#!/usr/bin/env python3
"""Build 4-page proposal PDF (stdlib only)."""
pages=[
["Spend It Right","EnCode 2027 - IIT Guwahati x Live2.ai | Round 1","Team: CodeWithDevojeet (solo, pending confirmation)","","Problem","A brand manager has a goal and a budget (e.g. Rs 10,00,000) but no","reliable way to choose creators: follower counts mislead, prices are","opaque, and fake engagement is common.","","Our answer","Type the goal in plain English / Hindi / Hinglish. Three agents build","a plan you can question, change and approve:","- Trend Scout: topic momentum for the category","- Influencer Intel: ridge model predicting next-post views (range)","- Campaign Auditor: fake-follower / brand-safety veto","","Output: who to fund, how much, expected views as a low-high range,","why, what was given up, and what could prove the plan wrong.","Human checkpoint: nothing is booked until the manager approves."],
["Model and honest evaluation","","Features: log followers, engagement rate, topic trend, tutorial","format, fake-follower risk, post recency. Target: log10 views.","Model: ridge regression (lambda=2), trained in-browser and in","train_model.py with identical maths.","","Temporal split (no leakage): older posts train, newer posts test.","Demo run: 480 train posts, 192 test posts (48 creators x 14).","","Results on labelled synthetic demo data:","- Model MAE (log10 views): 0.086","- Creator recent-average baseline MAE: 0.117  (model ~26% lower)","- 80% prediction range: half-width 0.146 log10, coverage 80%","","Plan test at Rs 10 lakh budget, scored on later posts:","- Funded plan: 14 creators, Rs 7,86,000, 11.76M actual views","- Most-followed: 8 creators, Rs 9,10,500, 13.24M actual views","- Views per rupee: 14.97 vs 14.54 - funded plan is slightly more","  efficient but delivers fewer total views. We report both."],
["Guardrails and pushback","","- Auditor veto: fake-risk > 42% or safety < 62% blocks funding,","  even if Trend Scout likes the creator (disagreement shown in log)","- Hard budget cap, 8% contingency reserve, 20% per-creator cap","- 'Why not Creator 07?' explains rank, veto or budget exclusion","- Budget slider / 'Cut to Rs 6,00,000' re-plans instantly","- Approval requires risk acknowledgement; export JSON / print PDF","","Data honesty (important)","This prototype ships with a clearly labelled SYNTHETIC demo dataset","(48 anonymised simulated creators, simulated prices) so the full","experience works offline. No real people, no invented claims.","","Before final submission we will swap in real public post data","(public accounts only, names hidden), rerun train_model.py and","evaluate_plan.py, and replace every metric above with real results,","including where the model loses. LLM-guessing baseline still to run."],
["Reproduce","","Live demo: https://devojeet12422.github.io/encode-spend-it-right/","Repo: https://github.com/devojeet12422/encode-spend-it-right","","  python3 generate_demo_data.py   # demo_posts.csv (seed 42)","  python3 train_model.py demo_posts.csv","  python3 evaluate_plan.py","  python3 -m http.server 8000     # open index.html","","Limits","- Synthetic data cannot prove real-world accuracy","- Prices simulated; real negotiation differs","- Trend/safety scores are demo signals, need real sources","- Single-file app; no live creator outreach or booking","","Roadmap: real public dataset, LLM baseline, price bands from","public rate cards, Hindi voice brief, reserve auto-swap.","","Deadline: 6 Jan 2027, 11:59 PM IST. Not submitted - awaiting review."]]
def esc(s): return s.replace("\\","\\\\").replace("(","\\(").replace(")","\\)")
objs=[]; 
content_ids=[]
for page in pages:
    lines=[]; y=800
    for i,line in enumerate(page):
        size=22 if i==0 and page is pages[0] else 13
        lines.append(f"BT /F1 {size} Tf 50 {y} Td ({esc(line)}) Tj ET"); y-=24 if size==22 else 19
    stream="\n".join(lines).encode()
    objs.append(b"<< /Length %d >>\nstream\n"%len(stream)+stream+b"\nendstream")
    content_ids.append(len(objs))
page_ids=[]
for cid in content_ids:
    objs.append(f"<< /Type /Page /Parent PAGES /MediaBox [0 0 595 842] /Contents {cid} 0 R /Resources << /Font << /F1 FONT 0 R >> >> >>".encode())
    page_ids.append(len(objs))
objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"); font_id=len(objs)
kids=" ".join(f"{i} 0 R" for i in page_ids)
objs.append(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode()); pages_id=len(objs)
objs.append(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode()); cat_id=len(objs)
out=b"%PDF-1.4\n"; offsets=[]
for i,obj in enumerate(objs,1):
    obj=obj.replace(b"PAGES",str(pages_id).encode()).replace(b"FONT",str(font_id).encode())
    offsets.append(len(out)); out+=f"{i} 0 obj\n".encode()+obj+b"\nendobj\n"
xref=len(out); out+=f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode()
for o in offsets: out+=f"{o:010d} 00000 n \n".encode()
out+=f"trailer << /Size {len(objs)+1} /Root {cat_id} 0 R >>\nstartxref\n{xref}\n%%EOF".encode()
open("encode-round1-proposal.pdf","wb").write(out)
print("encode-round1-proposal.pdf",len(out),"bytes,",len(pages),"pages")

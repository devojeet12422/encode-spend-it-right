#!/usr/bin/env python3
"""Build 4-page proposal PDF (stdlib only)."""
pages=[['Spend It Right', 'EnCode 2027 - IIT Guwahati x Live2.ai | Round 1', 'Team: CodeWithDevojeet (solo)', '', 'Problem', 'A brand manager has a goal and a budget (Rs 10,00,000) but no', 'reliable way to choose creators: follower counts mislead, prices are', 'opaque, and view volatility is hidden.', '', 'Our answer', 'Type the goal in plain English / Hindi / Hinglish. Three agents:', '- Trend Scout: newer vs older median trend ratio (real posts)', '- Influencer Intel: ridge + recent-average blend, 80% range', '- Campaign Auditor: volatility / views-per-follower veto', '', 'Output: who to fund, how much, expected views low-high, why,', 'what was given up, what could prove it wrong. Human approves.'], ['Real data and honest evaluation', '', 'Source: CC0 public dataset (mukhopadhyay/youtubers-saying-things),', '2,515 YouTube videos, 91 channels, ~Feb 2022. Names/titles dropped.', 'Kept: 89 creators, 2,491 posts. Prices simulated (Rs100 CPM), labelled.', 'No engagement/fake scores invented - dataset has none.', '', 'Temporal split per creator: 1,629 train / 773 test posts.', '- Ridge model MAE (log10 views): 0.134', '- Recent-average baseline MAE: 0.133 (model alone does NOT beat it)', '- Blend (final predictor) MAE: 0.131', '- LLM guessing MAE (30 posts, features only): 0.157', '- 80% range half-width 0.199, test coverage 81%', '', 'Worst: Creator 64 MAE 0.572, Creator 74 MAE 0.512 - volatile', 'creators are where prediction fails; Auditor flags them.'], ['Plan test and guardrails', '', 'Rs 10 lakh budget, scored on REAL later posts, simulated prices:', '- Funded: 8 creators, Rs 8,94,500, 10.07M actual views (11.26/Rs)', '- Most-followed: 6, Rs 9,10,500, 10.62M views (11.66/Rs)', 'Funded plan LOSES slightly: Tech fit + volatility veto cost views.', 'We report both - efficiency is not the only goal, fit matters.', '', 'Guardrails', '- Auditor veto: volatility IQR > 1.0 or views/follower >3 or <0.02', '  (12 creators flagged; disagreement shown in agent log)', '- Hard budget cap, 8% contingency, 20% per-creator cap', "- 'Why not Creator 07?' explains rank/veto; budget cut re-plans", '- Approval needs risk acknowledgement; export JSON / print PDF'], ['Reproduce and limits', '', 'Live: https://devojeet12422.github.io/encode-spend-it-right/', 'Repo: https://github.com/devojeet12422/encode-spend-it-right', '', '  python3 train_real.py       # real-data training + metrics', '  python3 evaluate_real.py    # plan test + LLM baseline', '  python3 make_pdf.py         # this PDF', '', 'Limits (disclosed)', '- Views/subscribers rounded public counts; release age coarse', '- Older videos had longer to accumulate views', '- 2022 mega-creators, not 2027 Indian micro-creators', '- Prices simulated; real negotiation differs', '', 'Roadmap: fresh Indian creator dataset with consent, real rate', 'cards, engagement data, Hindi voice brief, reserve auto-swap.', '', 'Deadline 6 Jan 2027 11:59 PM IST. Not submitted - awaiting review.']]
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

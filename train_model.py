#!/usr/bin/env python3
"""Train Influencer Intel on real public post data (stdlib only).

Usage: python3 train_model.py posts.csv
CSV columns: creator,followers,engagement_rate,trend,tutorial,fake_risk,post_index,views
Temporal split: posts with post_index < 10 train, the rest test.
Prints ridge weights, MAE vs creator-recent-average baseline, 80% coverage.
"""
import csv, math, sys
from collections import defaultdict

def feats(r):
    return [1.0, math.log10(float(r["followers"])), float(r["engagement_rate"]),
            float(r["trend"]), float(r["tutorial"]), float(r["fake_risk"]),
            float(r["post_index"]) / 14.0]

def train_ridge(rows, lam=2.0):
    d = len(rows[0][0]); A = [[0.0]*d for _ in range(d)]; b = [0.0]*d
    for x, y in rows:
        for i in range(d):
            b[i] += x[i]*y
            for j in range(d): A[i][j] += x[i]*x[j]
    for i in range(1, d): A[i][i] += lam
    for i in range(d):
        piv = A[i][i]
        A[i] = [v/piv for v in A[i]]; b[i] /= piv
        for k in range(d):
            if k != i:
                f = A[k][i]
                A[k] = [a - f*c for a, c in zip(A[k], A[i])]; b[k] -= f*b[i]
    return b

def main(path):
    rows = list(csv.DictReader(open(path)))
    train = [(feats(r), math.log10(float(r["views"]))) for r in rows if int(r["post_index"]) < 10]
    test = [r for r in rows if int(r["post_index"]) >= 10]
    w = train_ridge(train)
    by_creator = defaultdict(list)
    for r in rows:
        if int(r["post_index"]) < 10: by_creator[r["creator"]].append(math.log10(float(r["views"])))
    mae = base = 0.0; resid = []
    for r in test:
        pred = sum(a*b for a, b in zip(feats(r), w)); y = math.log10(float(r["views"]))
        mae += abs(pred-y); resid.append(abs(pred-y))
        recent = by_creator[r["creator"]][-4:]; base += abs(sum(recent)/len(recent)-y)
    resid.sort(); q80 = resid[int(len(resid)*0.8)]
    cover = sum(1 for r in test if abs(sum(a*b for a, b in zip(feats(r), w))
                - math.log10(float(r["views"]))) <= q80)
    print("weights:", [round(v, 4) for v in w])
    print(f"train posts={len(train)} test posts={len(test)}")
    print(f"model MAE (log10 views) = {mae/len(test):.3f}")
    print(f"recent-average baseline MAE = {base/len(test):.3f}")
    print(f"80% range half-width = {q80:.3f} log10, coverage = {cover/len(test)*100:.0f}%")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "posts.csv")

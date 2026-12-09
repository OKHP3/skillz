#!/usr/bin/env python3
"""Plan, shard and verify a corpus-perfection run.

  plan    Hash every graded original and split the work into N shards by role folder.
  verify  Prove no original changed, every original has a -PFCT sibling, and list
          numbers that appear in a PFCT but in neither its original nor the master sources.

The grades file comes from `grade_resumes.py catalog`. Nothing here edits a résumé.
"""
import argparse, collections, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import grade_resumes as G  # noqa: E402

def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()

def pfct_of(rel):
    stem, ext = os.path.splitext(rel)
    return f"{stem}-PFCT{ext}"

def plan(a):
    rows = [r for r in json.load(open(a.grades, encoding="utf8"))["rows"] if "-PFCT" not in r["file"]]
    os.makedirs(a.run_dir, exist_ok=True)
    hashes = {r["path"]: sha(os.path.join(a.root, r["path"])) for r in rows}
    json.dump(hashes, open(os.path.join(a.run_dir, "originals-sha256.json"), "w"), indent=0)
    by = collections.defaultdict(list)
    for r in rows:
        by[r["path"].split("/")[0]].append(r)
    shards = [[] for _ in range(a.shards)]
    for folder, lst in sorted(by.items(), key=lambda kv: -len(kv[1])):
        i = min(range(a.shards), key=lambda k: sum(len(x["files"]) for x in shards[k]))
        shards[i].append({"folder": folder, "files": lst})
    for i, s in enumerate(shards, 1):
        s.sort(key=lambda x: x["folder"])
        json.dump(s, open(os.path.join(a.run_dir, f"shard-{i}.json"), "w", encoding="utf8"), indent=1, ensure_ascii=False)
        print(f"shard {i}: {sum(len(x['files']) for x in s)} files in {len(s)} folders")
    print(f"hashed {len(hashes)} originals")

def verify(a):
    hashes = json.load(open(os.path.join(a.run_dir, "originals-sha256.json")))
    ledger = json.load(open(a.ledger, encoding="utf8"))
    allowed = G.load_allowed_numbers(a.career_root, ledger)
    changed = [p for p, h in hashes.items() if sha(os.path.join(a.root, p)) != h]
    missing = [p for p in hashes if not os.path.exists(os.path.join(a.root, pfct_of(p)))]
    new_numbers, ratios, unreadable = {}, [], []
    for p in hashes:
        q = os.path.join(a.root, pfct_of(p))
        if not os.path.exists(q):
            continue
        to, tp = G.docx_text(os.path.join(a.root, p)), G.docx_text(q)
        if len(tp.split()) < 50:
            unreadable.append(pfct_of(p))   # truncated, corrupt or empty output is a failure
            continue
        extra = sorted(G.numbers_in(tp) - G.numbers_in(to) - allowed)
        if extra:
            new_numbers[pfct_of(p)] = extra
        ratios.append(len(tp.split()) / max(1, len(to.split())))
    report = {"originals": len(hashes), "originals_changed": changed, "missing_pfct": missing,
              "pfct_unreadable_or_empty": unreadable,
              "pfct_numbers_not_in_original_or_master": new_numbers,
              "word_ratio_min": round(min(ratios), 2) if ratios else None,
              "word_ratio_max": round(max(ratios), 2) if ratios else None}
    print(json.dumps(report, indent=1, ensure_ascii=False))
    ok = not changed and not missing and not unreadable and not new_numbers
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["plan", "verify"])
    ap.add_argument("--root", required=True, help="Folder of role-specific résumés")
    ap.add_argument("--run-dir", required=True, help="Private folder for shards, hashes and reports")
    ap.add_argument("--grades", help="plan: resume-grades.json from grade_resumes.py catalog")
    ap.add_argument("--shards", type=int, default=5)
    ap.add_argument("--ledger", help="verify: candidate fact ledger")
    ap.add_argument("--career-root", help="verify: root the ledger paths are relative to")
    a = ap.parse_args()
    plan(a) if a.mode == "plan" else verify(a)

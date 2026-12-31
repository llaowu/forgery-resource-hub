# -*- coding: utf-8 -*-
"""
EmoFake acoustic prosody & voice-quality measurement pipeline (CPU only, Praat via parselmouth).

Downloads EmoFake test audio (3 parquet shards, ~1.5 GB total) and 5 models' public
per-utterance scores from SpeechAntiSpoofingBenchmarks on Hugging Face, extracts clean
prosodic features with Praat (pitch in semitones, pitch movement, active intensity,
harmonic-to-noise ratio), merges with model scores, and outputs a per-sample feature
CSV plus summary tables.

Usage:
    pip install pyarrow soundfile praat-parselmouth numpy pandas scikit-learn matplotlib openpyxl
    python runprosody.py --workdir ./prosody_work
"""
import os
import re
import json
import time
import argparse
from io import BytesIO
from multiprocessing import Pool

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import soundfile as sf
import parselmouth
from parselmouth.praat import call

HF_DATASET = "https://huggingface.co/datasets/SpeechAntiSpoofingBenchmarks/EmoFake_test/resolve/main"
SUBMISSIONS = [
    ("AASIST", "aasist.yaml"),
    ("ProSDD-ASV19", "prosdd-asv19.yaml"),
    ("W2V2-AASIST", "w2v2-aasist.yaml"),
    ("Whisper-MFCC-MesoNet", "whisper-mfcc-mesonet.yaml"),
    ("XLSR-SLS", "xlsr-sls.yaml"),
]


def download(url, dest):
    import urllib.request
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".part"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r, open(tmp, "wb") as f:
        while True:
            chunk = r.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)
    os.replace(tmp, dest)
    return dest


def extract_one(item):
    fname, wav_bytes, label, notes_str = item
    y, sr = sf.read(BytesIO(wav_bytes), dtype="float32")
    if y.ndim > 1:
        y = y.mean(axis=1)
    dur = float(len(y) / sr)
    hop = int(sr * 0.02)
    n_frames = int(len(y) // hop)
    if n_frames < 5:
        return {"filename": fname, "is_fake": int(label), "error": "too_short"}
    frames = np.lib.stride_tricks.sliding_window_view(y, hop)[:n_frames]
    db = 20.0 * np.log10(np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12))
    p95 = float(np.percentile(db, 95))
    active = db >= (p95 - 25.0)
    act_db = db[active]

    # Voiced active segment rate proxy (runs of >=5 consecutive active frames, i.e. >=100 ms)
    runs = 0
    run_len = 0
    for a in active:
        if a:
            run_len += 1
        else:
            if run_len >= 5:
                runs += 1
            run_len = 0
    if run_len >= 5:
        runs += 1

    snd = parselmouth.Sound(y, sr)
    pitch = call(snd, "To Pitch (ac)", 0.01, 75.0, 15, "no", 0.03, 0.45, 0.01, 0.35, 0.14, 500.0)
    f0 = pitch.selected_array["frequency"]
    f0v = f0[f0 > 0]
    med = float(np.median(f0v)) if len(f0v) else 1.0
    f0_sem_std = float(np.std(12.0 * np.log2(f0v / med))) if len(f0v) >= 5 else 0.0
    f0_range_sem = float(12.0 * np.log2(np.percentile(f0v, 95) / np.percentile(f0v, 5))) if len(f0v) >= 5 else 0.0
    f0_move = 0.0
    if len(f0v) >= 10:
        seq = 12.0 * np.log2(np.maximum(f0[f0 > 0], 1.0) / med)
        d = np.abs(np.diff(seq))
        d = d[d < 6.0]
        f0_move = float(np.mean(d)) if len(d) > 5 else 0.0

    harm = call(snd, "To Harmonicity (cc)" if False else "To Harmonicity (cc)", 0.01, 75.0, 0.1, 1.0)
    hv = harm.values[0]
    hv = hv[hv > -30]
    hnr_mean = float(np.mean(hv)) if len(hv) > 5 else 0.0

    meta = json.loads(notes_str)
    spk = str(meta.get("speaker_id") or fname.split("_")[0]).zfill(4)
    method = meta.get("method") or "Real"
    emo_raw = meta.get("emotion") or ""
    if int(label) == 1:
        m = re.match(r"Sad2(.+)", emo_raw)
        tgt = m.group(1) if m else emo_raw
    else:
        tgt = emo_raw or fname.split("_")[1]

    return {
        "filename": fname, "speaker_id": spk, "is_fake": int(label),
        "method": method, "target_emotion": tgt, "duration": round(dur, 4),
        "f0_mean": round(float(f0v.mean()) if len(f0v) else 0.0, 3),
        "f0_sem_std": round(f0_sem_std, 4),
        "f0_range_sem": round(f0_range_sem, 4),
        "f0_move": round(f0_move, 4),
        "voiced_frac": round(float(len(f0v) / len(f0)) if len(f0) else 0.0, 4),
        "voiced_runs_per_sec": round(float(runs / max(dur, 0.1)), 4),
        "pause_frac": round(float(1.0 - np.mean(active)), 4),
        "active_int_std": round(float(np.std(act_db)) if len(act_db) > 5 else 0.0, 4),
        "hnr_mean": round(hnr_mean, 3),
    }


def run_extraction(workdir):
    cache = os.path.join(workdir, "data_cache")
    rows = []
    with Pool(processes=min(12, os.cpu_count() or 4)) as pool:
        for i in range(3):
            p = download(f"{HF_DATASET}/data/test-{i:05d}-of-00003.parquet", os.path.join(cache, f"test-{i:05d}-of-00003.parquet"))
            tbl = pq.read_table(p, columns=["path", "audio", "label", "notes"])
            items = [(r["path"], r["audio"]["bytes"], r["label"], r["notes"]) for r in tbl.to_pylist()]
            del tbl
            for row in pool.imap_unordered(extract_one, items, chunksize=16):
                rows.append(row)
    df = pd.DataFrame(rows)
    out_path = os.path.join(workdir, "prosody_features.csv")
    df.to_csv(out_path, index=False)
    return df


def load_model_scores(workdir):
    import urllib.request
    cache = os.path.join(workdir, "data_cache", "scores")
    os.makedirs(cache, exist_ok=True)
    out = {}
    for name, yf in SUBMISSIONS:
        ypath = download(f"{HF_DATASET}/submissions/{yf}", os.path.join(cache, yf))
        scores_url = None
        with open(ypath, encoding="utf-8") as f:
            for line in f:
                if line.strip().startswith("scores_url:"):
                    scores_url = line.split(":", 1)[1].strip().strip("'\"").strip('"')
                    break
        if not scores_url:
            raise RuntimeError("scores_url not found in " + yf)
        spath = download(scores_url, os.path.join(cache, yf.replace(".yaml", ".scores.txt")))
        sc = {}
        with open(spath, encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 2:
                    sc[parts[0].replace(".wav", "")] = float(parts[-1])
        out[name] = sc
    return out


def compute_miss_summary(df, score_map):
    d = df.copy()
    d["stem"] = d["filename"].str.replace(".wav", "", regex=False)
    models = list(score_map.keys())
    for m in models:
        d[m + "_score"] = d["stem"].map(score_map[m])
        assert d[m + "_score"].notna().all()
    cuts = {}
    for spk in sorted(d["speaker_id"].unique()):
        r = d[(d["is_fake"] == 0) & (d["speaker_id"] == spk)]
        for m in models:
            cuts[(spk, m)] = np.sort(r[m + "_score"].values)[int(len(r) * 0.10)]
    rows = []
    for m in models:
        for meth in ["S3", "S4", "S5", "S6", "S7"]:
            row = {"model": m, "method": meth}
            for spk in sorted(d["speaker_id"].unique()):
                sub = d[(d["method"] == meth) & (d["speaker_id"] == spk)]
                miss = (sub[m + "_score"] > cuts[(spk, m)]).mean() * 100
                row["miss_spk_" + spk + "_pct"] = round(float(miss), 3)
            all_sub = d[d["method"] == meth]
            cut_arr = [cuts[(s, m)] for s in all_sub["speaker_id"]]
            row["miss_pooled_pct"] = round(float(np.mean(all_sub[m + "_score"].values > np.array(cut_arr)) * 100), 3)
            rows.append(row)
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", default=os.path.dirname(os.path.abspath(__file__)))
    args = parser.parse_args()
    os.makedirs(args.workdir, exist_ok=True)
    t0 = time.time()
    feat_csv = os.path.join(args.workdir, "prosody_features.csv")
    if os.path.exists(feat_csv):
        df = pd.read_csv(feat_csv, dtype={"speaker_id": str})
        print("Loaded cached features:", len(df))
    else:
        df = run_extraction(args.workdir)
        print(f"Extracted {len(df)} utterances in {time.time() - t0:.1f}s")
    score_map = load_model_scores(args.workdir)
    ms = compute_miss_summary(df, score_map)
    out_ms = os.path.join(args.workdir, "prosody_miss_summary.csv")
    ms.to_csv(out_ms, index=False)
    print("Summary saved:", out_ms)
    print(ms.to_string(index=False))


if __name__ == "__main__":
    main()

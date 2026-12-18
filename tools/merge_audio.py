#!/usr/bin/env python3
"""Fetch the separate DASH audio tracks from v.redd.it and mux them into the
archived videos (lossless stream copy).

Reddit's v.redd.it serves video and audio as separate DASH files. The videos
archived in 2026-11 are video-only mp4 files; the audio track is listed in
each post's DASHPlaylist.mpd manifest (BaseURL "DASH_audio.mp4", or
"CMAF_AUDIO_64.mp4" for CMAF-era uploads) and can still be fetched directly.

For every ok video entry in raw/media_index.json whose local file exists:
  1. fetch the manifest and locate the audio AdaptationSet BaseURL
  2. download the audio file into a temp directory
  3. mux video + audio with ffmpeg stream copy (-shortest), verify with
     ffprobe (1 h264 video + 1 aac audio, duration within 0.5s of the source
     video) and a full decode pass, then replace the file in raw/media and
     site/assets/media (same filename, so every reference stays valid)
  4. videos whose manifest has no audio AdaptationSet are recorded as
     "silent_at_source" -- the source upload itself has no audio track

Writes raw/audio_merge.json with the full per-post record. Safe to re-run:
videos that already contain an audio stream are skipped.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw")
SITE_MEDIA = os.path.join(ROOT, "site", "assets", "media")

FFMPEG = r"C:\Program Files\ffmpeg\bin\ffmpeg.exe"
FFPROBE = r"C:\Program Files\ffmpeg\bin\ffprobe.exe"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

MANIFEST_URL = "https://v.redd.it/{mid}/DASHPlaylist.mpd"
AUDIO_RE = re.compile(r'contentType="audio".*?<BaseURL>(.*?)</BaseURL>', re.S)
MID_RE = re.compile(r"v\.redd\.it/([^/]+)/")


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    """Return (streams, duration_seconds) via ffprobe."""
    r = run([FFPROBE, "-v", "error", "-show_streams", "-show_format",
             "-of", "json", path])
    d = json.loads(r.stdout)
    dur = float(d["format"]["duration"])
    return d["streams"], dur


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find_video_items():
    with open(os.path.join(RAW, "media_index.json"), encoding="utf-8") as f:
        index = json.load(f)
    items = []
    for url, entry in index.items():
        if entry.get("kind") != "video" or entry.get("status") != "ok":
            continue
        local_rel = entry["local"]  # e.g. media/<pid>/<file>
        local_abs = os.path.join(RAW, *local_rel.split("/"))
        if not os.path.isfile(local_abs):
            continue
        m = MID_RE.search(url)
        if not m:
            continue
        items.append({
            "post_id": entry["post_id"],
            "local_rel": local_rel,
            "local_abs": local_abs,
            "mid": m.group(1),
            "url": url,
        })
    # one entry per local file (duplicate URL variants can share a basename)
    dedup = {it["local_abs"]: it for it in items}
    return sorted(dedup.values(), key=lambda it: it["local_rel"])


def manifest_audio_base(mid):
    req = urllib.request.Request(MANIFEST_URL.format(mid=mid), headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        mpd = r.read().decode("utf-8", "replace")
    m = AUDIO_RE.search(mpd)
    return m.group(1).strip() if m else None


def download(url, dest):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)
    return os.path.getsize(dest)


def mux(video, audio, out):
    """Stream-copy mux; returns the ffmpeg method used or raises."""
    base = [FFMPEG, "-y", "-v", "error", "-i", video, "-i", audio,
            "-map", "0:v:0", "-map", "1:a:0", "-shortest"]
    for method, extra in (("stream_copy", ["-c", "copy"]),
                          ("aac_reencode", ["-c:v", "copy", "-c:a", "aac", "-b:a", "160k"])):
        r = run(base + extra + [out])
        if r.returncode == 0 and os.path.isfile(out) and os.path.getsize(out) > 0:
            return method
        err = (r.stderr or "").strip().splitlines()
        last_err = err[-1] if err else f"exit {r.returncode}"
    raise RuntimeError(f"ffmpeg mux failed: {last_err}")


def verify_merged(out_path, video_dur):
    streams, dur = probe(out_path)
    v = [s for s in streams if s["codec_type"] == "video"]
    a = [s for s in streams if s["codec_type"] == "audio"]
    if len(v) != 1 or len(a) != 1:
        raise RuntimeError(f"expected 1 video + 1 audio stream, got {len(v)}v/{len(a)}a")
    if v[0]["codec_name"] != "h264":
        raise RuntimeError(f"video codec changed: {v[0]['codec_name']}")
    if a[0]["codec_name"] not in ("aac",):
        raise RuntimeError(f"unexpected audio codec: {a[0]['codec_name']}")
    if abs(dur - video_dur) > 0.5:
        raise RuntimeError(f"duration drift: {dur:.3f}s vs {video_dur:.3f}s")
    # full decode pass: any corruption shows up as a non-zero exit
    r = run([FFMPEG, "-v", "error", "-i", out_path, "-f", "null", "-"])
    if r.returncode != 0:
        raise RuntimeError(f"decode check failed: {(r.stderr or '').strip()[-200:]}")
    return {"video_codec": v[0]["codec_name"], "audio_codec": a[0]["codec_name"],
            "duration": round(dur, 3)}


def main():
    items = find_video_items()
    print(f"video files in raw/media: {len(items)}")
    tmpdir = tempfile.mkdtemp(prefix="rsa_audio_")
    records, merged, silent, skipped, failed = [], 0, 0, 0, 0

    for it in items:
        rec = {"post_id": it["post_id"], "mid": it["mid"],
               "video_file": it["local_rel"], "source_url": it["url"]}
        try:
            streams_before, video_dur = probe(it["local_abs"])
            if any(s["codec_type"] == "audio" for s in streams_before):
                rec.update(status="skipped_already_has_audio")
                skipped += 1
                print(f"  [skip] {it['local_rel']} already has audio", flush=True)
                records.append(rec)
                continue

            base = manifest_audio_base(it["mid"])
            if not base:
                rec.update(status="silent_at_source",
                           note="manifest has no audio AdaptationSet")
                silent += 1
                print(f"  [silent] {it['local_rel']} (no audio track at source)", flush=True)
                records.append(rec)
                continue

            audio_url = f"https://v.redd.it/{it['mid']}/{base}"
            audio_tmp = os.path.join(tmpdir, f"{it['post_id']}_{base}")
            audio_bytes = download(audio_url, audio_tmp)

            merged_tmp = os.path.join(tmpdir, f"{it['post_id']}_merged.mp4")
            method = mux(it["local_abs"], audio_tmp, merged_tmp)
            check = verify_merged(merged_tmp, video_dur)

            site_abs = os.path.join(SITE_MEDIA, it["post_id"],
                                    os.path.basename(it["local_abs"]))
            shutil.copyfile(merged_tmp, it["local_abs"])
            if os.path.isfile(site_abs):
                shutil.copyfile(merged_tmp, site_abs)

            rec.update(status="merged", audio_base=base, audio_url=audio_url,
                       audio_bytes=audio_bytes, method=method,
                       video_duration_before=round(video_dur, 3),
                       **check,
                       merged_bytes=os.path.getsize(it["local_abs"]),
                       sha256=sha256(it["local_abs"]))
            merged += 1
            print(f"  [ok] {it['local_rel']} <- {base} ({method}, "
                  f"{audio_bytes} bytes)", flush=True)
        except Exception as e:  # per-post isolation: keep going
            rec.update(status="failed", error=str(e)[:300])
            failed += 1
            print(f"  [FAIL] {it['local_rel']}: {e}", flush=True)
        records.append(rec)

    summary = {
        "date": "2026-12-19",
        "tool": "tools/merge_audio.py",
        "video_files_found": len(items),
        "merged": merged,
        "silent_at_source": silent,
        "skipped_already_has_audio": skipped,
        "failed": failed,
        "note": ("v.redd.it serves video and audio as separate DASH files; "
                 "the audio track (DASH_audio.mp4 / CMAF_AUDIO_64.mp4 per "
                 "DASHPlaylist.mpd) was fetched and losslessly muxed into the "
                 "archived mp4 files. Videos whose source upload has no audio "
                 "track remain silent."),
    }
    with open(os.path.join(RAW, "audio_merge.json"), "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "records": records}, f,
                  ensure_ascii=False, indent=1)

    print(f"\ndone: merged={merged} silent_at_source={silent} "
          f"skipped={skipped} failed={failed}")
    print("wrote raw/audio_merge.json")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys_exit = main()
    raise SystemExit(sys_exit)

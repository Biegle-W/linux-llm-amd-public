"""Copy every generated image/video sample into graphics/samples with embedded workflow metadata removed.
PNG pixels and the encoded MP4 streams are unchanged. Writes graphics/samples/media-manifest.json and a contact sheet.

Clips from dated reports that live outside the ComfyUI output folder are added one at a time with
  python3 graphics/export-samples.py --add SOURCE.mp4 DEST.mp4 META.json
DEST is relative to graphics/samples. META.json holds the report fields (prompt, size, frames, steps, engine, seconds) and an optional "poster_seconds".
The copy is remuxed without re-encoding, with its index moved to the front for web playback, and gets a JPEG poster
beside it (the first frame unless poster_seconds is set). Such rows carry "curated": true
and are kept, after their hashes are checked, whenever the samples are refreshed."""
import argparse, datetime, hashlib, io, json, subprocess
from pathlib import Path
from PIL import Image
ROOT = Path.home() / "Desktop/local-llm"
SRC, DST = ROOT / "graphics/outputs", ROOT / "graphics/samples"
MANIFEST = DST / "media-manifest.json"
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--add", nargs=3, metavar=("SOURCE", "DEST", "META"), help="add one curated MP4 from a dated report")
args = ap.parse_args()
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
first_frame = lambda p, at=0: Image.open(io.BytesIO(subprocess.check_output(["ffmpeg", "-v", "error", "-ss", str(at), "-i", str(p), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"])))
rows, thumbs = [], []

def thumb(rel, im):
    t = im.convert("RGB"); t.thumbnail((256, 256)); thumbs.append((rel, t))

def video(src, out, faststart=()):
    """Remux src to out with all container metadata dropped and the streams copied; return the probed fields."""
    if not out.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0", "-c", "copy", "-map_metadata", "-1", "-fflags", "+bitexact", *faststart, str(out)], check=True)
    pr = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_name,width,height,nb_read_frames:format=duration:format_tags", "-of", "json", str(out)]))
    v = next(s for s in pr["streams"] if s.get("width"))
    tags = {k: v2 for k, v2 in pr.get("format", {}).get("tags", {}).items() if k not in ("major_brand", "minor_version", "compatible_brands", "encoder")}
    assert not tags, (out, tags)
    info = dict(kind="video", width=v["width"], height=v["height"], frames=int(v["nb_read_frames"]), streams=[s["codec_name"] for s in pr["streams"]], streams_copied=True)
    return info, float(pr["format"]["duration"])

for src in sorted(p for p in SRC.rglob("*") if p.is_file()):
    rel = src.relative_to(SRC); out = DST / rel; out.parent.mkdir(parents=True, exist_ok=True)
    row = {"file": str(rel), "generated": datetime.date.fromtimestamp(src.stat().st_mtime).isoformat(), "source_sha256": sha(src)}
    if src.suffix.lower() == ".png":
        im = Image.open(src); im.load(); clean = Image.new(im.mode, im.size); clean.putdata(list(im.getdata()))
        if not out.exists(): clean.save(out, "PNG")
        chk = Image.open(out); chk.load()
        assert chk.tobytes() == im.tobytes() and not chk.info, rel
        row.update(kind="image", width=im.width, height=im.height, pixels_unchanged=True)
        thumb(str(rel), im)
    elif src.suffix.lower() == ".mp4":
        row.update(video(src, out)[0]); thumb(str(rel), first_frame(out))
    else:
        print("skipped", rel); continue
    row.update(bytes=out.stat().st_size, sha256=sha(out)); rows.append(row)

curated = [r for r in (json.loads(MANIFEST.read_text())["artifacts"] if MANIFEST.exists() else []) if r.get("curated")]
if args.add:
    src, rel, meta = Path(args.add[0]), args.add[1], json.loads(Path(args.add[2]).read_text())
    out, poster = DST / rel, Path(rel).with_suffix(".poster.jpg")
    assert src.suffix.lower() == ".mp4" and out.suffix == ".mp4" and DST in out.resolve().parents, rel
    assert not out.exists() and rel not in {r["file"] for r in rows + curated}, f"{rel} already exists"
    out.parent.mkdir(parents=True, exist_ok=True)
    row = {"file": rel, "generated": datetime.date.fromtimestamp(src.stat().st_mtime).isoformat(), "source_sha256": sha(src), "curated": True, **meta}
    info, duration = video(src, out, ("-movflags", "+faststart"))
    for k in ("width", "height", "frames"):
        assert k not in meta or meta[k] == info[k], (k, meta[k], info[k])
    row.setdefault("poster_seconds", 0)
    first_frame(out, row["poster_seconds"]).convert("RGB").save(DST / poster, "JPEG", quality=90)
    row.update(info, duration_seconds=round(duration, 3), poster=str(poster), poster_sha256=sha(DST / poster))
    row.update(bytes=out.stat().st_size, sha256=sha(out)); curated.append(row)
for r in curated:
    assert sha(DST / r["file"]) == r["sha256"] and sha(DST / r["poster"]) == r["poster_sha256"], r["file"]
    thumb(r["file"], Image.open(DST / r["poster"]))
rows += curated

MANIFEST.write_text(json.dumps({"method": "Every file from the ComfyUI output folder, plus clips from dated reports marked curated (each with a JPEG poster); PNG pixels and encoded MP4 video/audio unchanged; embedded generation/workflow metadata removed", "count": len(rows), "artifacts": rows}, indent=1, ensure_ascii=False) + "\n")
cols = 9; r = (len(thumbs) + cols - 1) // cols; sheet = Image.new("RGB", (cols * 260, r * 260), "white")
for i, (_, t) in enumerate(thumbs): sheet.paste(t, ((i % cols) * 260 + 2, (i // cols) * 260 + 2))
sheet.save(DST / "contact-sheet.jpg", quality=80)
print(len(rows), "files", sum(x["bytes"] for x in rows) // 1048576, "MB"); print("\n".join(f"{i:2d} {n}" for i, (n, _) in enumerate(thumbs)))

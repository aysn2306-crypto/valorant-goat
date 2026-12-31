#!/usr/bin/env python3
"""Find and fetch single sounds from the free Sonniss GameAudioGDC bundles (2015 to 2019) without downloading the 7 GB zips.

  pip install remotezip
  sonniss.py index                          names of every sound, about a minute, saved as sonniss.tsv
  sonniss.py find "chain" "paper|page"      one search per word, prints pack, maker and seconds
  sonniss.py get "Metal_Chain_Hit_10"       fetches into ./raw and notes the source in raw/SOURCES.tsv

The mirror is the one Sonniss links to on its own page. The raw files never go into a repo or a public place (see SKILL.md, Licence).
"""
import argparse, concurrent.futures as cf, os, re, sys, urllib.parse, urllib.request

HOST = "https://ftpmirror.your.org/pub/misc/"
FOLDERS = ["sonniss2016/", "sonniss2017/", "sonniss2018/", "sonniss2019/", "sonniss/"]
AUDIO = (".wav", ".aif", ".aiff", ".flac", ".mp3", ".ogg")


def zips():
    out = []
    for d in FOLDERS:
        try:
            page = urllib.request.urlopen(HOST + d, timeout=60).read().decode("utf-8", "replace")
        except Exception as e:
            print("could not open", d, str(e)[:80], file=sys.stderr)
            continue
        out += [urllib.parse.urljoin(HOST + d, h) for h in re.findall(r'href="([^"]+\.zip)"', page)]
    return list(dict.fromkeys(out))


def retry(fn, what):
    for _ in range(3):
        try:
            return fn()
        except Exception as e:
            err = e
    print("FAILED", what, str(err)[:100], file=sys.stderr)


def index(path):
    from remotezip import RemoteZip

    def one(u):
        def go():
            with RemoteZip(u) as z:
                return [(u, i.filename, i.file_size) for i in z.infolist()
                        if i.filename.lower().endswith(AUDIO) and "__MACOSX" not in i.filename]
        return retry(go, u) or []
    urls = zips()
    n = 0
    with cf.ThreadPoolExecutor(4) as p, open(path, "w") as f:
        for rows in p.map(one, urls):
            for u, name, size in rows:
                # a few names in the packs hold tabs or line breaks
                f.write(f"{u}\t{size}\t{name.encode('unicode_escape').decode()}\n")
                n += 1
    print(n, "sounds from", len(urls), "zips ->", path)


def rows(path):
    if not os.path.exists(path):
        sys.exit(f"{path} is missing: run `sonniss.py index` first")
    for line in open(path):
        u, size, name = line.rstrip("\n").split("\t")
        yield u, int(size), name


def label(u, name):
    year = re.search(r"sonniss(20\d\d)", u)
    parts = name.replace("\\t", "").split("/")
    return (year.group(1) if year else "2015"), (parts[-2] if len(parts) > 1 else "?"), parts[-1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", choices=["index", "find", "get"])
    ap.add_argument("what", nargs="*", help="regular expressions, matched on maker, pack and file name")
    ap.add_argument("--list", default="sonniss.tsv")
    ap.add_argument("--out", default="raw")
    ap.add_argument("--max-mb", type=float, default=60, help="skip bigger files (default 60)")
    a = ap.parse_args()
    if a.do == "index":
        return index(a.list)
    if not a.what:
        ap.error("say what to look for")
    all_rows = list(rows(a.list))
    if a.do == "find":
        for w in a.what:
            hits = [r for r in all_rows if re.search(w, "/".join(r[2].split("/")[-2:]), re.I)]
            print(f"## {w}: {len(hits)}")
            for u, size, name in hits:
                y, pack, base = label(u, name)
                print(f"  {y} | {pack} | {base} | {size / 1e6:.1f} MB")
        return
    from remotezip import RemoteZip
    want = {}
    for u, size, name in all_rows:
        if any(re.search(w, name, re.I) for w in a.what):
            if size > a.max_mb * 1e6:
                print("skipped, too big:", name, f"{size / 1e6:.0f} MB")
            else:
                want.setdefault(u, []).append(name)
    os.makedirs(a.out, exist_ok=True)
    total = sum(map(len, want.values()))
    if total > 60:
        sys.exit(f"{total} files match: narrow the search")

    def one(item):
        u, names = item

        def go():
            done = []
            with RemoteZip(u) as z:
                for n in names:
                    base = re.sub(r"[\\/:*?\"<>|\t]+", "_", label(u, n)[2]).strip()
                    out = os.path.join(a.out, base)
                    if not os.path.exists(out):
                        with open(out + ".part", "wb") as f:
                            f.write(z.read(n.encode().decode("unicode_escape")))
                        os.rename(out + ".part", out)
                    done.append((base, *label(u, n)[:2], u))
            return done
        return retry(go, u) or []
    src = os.path.join(a.out, "SOURCES.tsv")
    seen = open(src).read() if os.path.exists(src) else ""
    got = 0
    with cf.ThreadPoolExecutor(4) as p:
        for res in p.map(one, want.items()):
            for base, year, pack, u in res:
                got += 1
                line = f"{base}\t{pack}\tSonniss GameAudioGDC {year}\t{u}\n"
                if line not in seen:
                    seen += line
                print(base, "|", pack, "|", year)
    open(src, "w").write(seen)
    print(f"{got} of {total} fetched into {a.out}/, sources in {src}")
    if got < total:
        sys.exit(1)


main()

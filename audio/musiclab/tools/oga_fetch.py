"""Fetch OpenGameArt sound packs: parse licence/author/files from page, download only CC0 / CC-BY (no SA/GPL/NC).
Usage: python -I oga_fetch.py slug1 slug2 ...   -> /home/user/musiclab/dl/oga/<slug>/ + meta.json + page.html"""
import sys, re, json, os, html, subprocess, urllib.request
ROOT = "/home/user/musiclab/dl/oga"
OK = {"CC0", "CC-BY 3.0", "CC-BY 4.0", "CC-BY 2.0", "CC-BY 1.0", "OGA-BY 3.0", "OGA-BY 4.0"}
def get(url):
    return subprocess.run(["curl", "-sSL", url], capture_output=True).stdout.decode("utf8", "replace")
def main():
    for slug in sys.argv[1:]:
        d = os.path.join(ROOT, slug); os.makedirs(d, exist_ok=True)
        url = "https://opengameart.org/content/" + slug
        page = get(url); open(os.path.join(d, "page.html"), "w").write(page)
        lic_block = re.search(r'field-name-field-art-licenses.*?</div></div></div>', page, re.S)
        lics = re.findall(r"license-name'>([^<]+)<", lic_block.group(0)) if lic_block else []
        au = re.search(r'field-name-author-submitter.*?<a href="/users/[^"]+">([^<]+)</a>', page, re.S)
        author = html.unescape(au.group(1)) if au else "?"
        attr = re.search(r'field-name-field-art-attribution.*?field-item even">(.*?)</div>', page, re.S)
        attr = html.unescape(re.sub("<[^>]+>", "", attr.group(1))).strip() if attr else ""
        title = re.search(r'<h2>([^<]+)</h2>', page) or re.search(r'<title>([^<|]+)', page)
        files = re.findall(r'<a href="(https://opengameart.org/sites/default/files/[^"]+)" type="[^"]*length=(\d+)"', page)
        good = [l for l in lics if l.strip() in OK]
        meta = dict(slug=slug, url=url, title=html.unescape(title.group(1)).strip() if title else slug, author=author,
                    licenses=lics, attribution=attr, files=[f for f, _ in files], chosen_license=None, downloaded=[])
        if not good:
            print(f"SKIP {slug}: licences {lics}"); meta["skipped"] = "licence"; 
        else:
            meta["chosen_license"] = "CC0" if "CC0" in good else good[0]
            for f, ln in files:
                if int(ln) > 120e6: print("  too big", f, ln); continue
                fn = os.path.join(d, os.path.basename(f))
                if not os.path.exists(fn):
                    subprocess.run(["curl", "-sSL", "-o", fn, f])
                meta["downloaded"].append(os.path.basename(f))
            print(f"OK {slug}: {meta['chosen_license']} by {author} files={meta['downloaded']}")
        json.dump(meta, open(os.path.join(d, "meta.json"), "w"), indent=1)
main()

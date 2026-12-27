"""Extract every downloaded pack archive into dl/x/<slug>/ (zip + 7z). Run with python -I."""
import os, sys, zipfile, glob, shutil
import py7zr
ROOT = "/home/user/musiclab/dl/oga"; OUT = "/home/user/musiclab/dl/x"
AUD = (".wav", ".ogg", ".mp3", ".flac", ".aif", ".aiff")
for d in sorted(glob.glob(ROOT + "/*/")):
    slug = os.path.basename(d.rstrip("/")); o = os.path.join(OUT, slug)
    if os.path.isdir(o) and "--force" not in sys.argv: continue
    os.makedirs(o, exist_ok=True)
    for f in os.listdir(d):
        p = os.path.join(d, f)
        try:
            if f.lower().endswith(".zip"):
                with zipfile.ZipFile(p) as z:
                    for n in z.namelist():
                        if n.lower().endswith(AUD + (".txt", ".md", ".html")) and ".." not in n and not n.startswith("/"):
                            z.extract(n, o)
            elif f.lower().endswith(".7z"):
                with py7zr.SevenZipFile(p) as z:
                    names = [n for n in z.getnames() if ".." not in n and not n.startswith("/")]
                    z.extract(path=o, targets=names)
            elif f.lower().endswith(AUD):
                shutil.copy(p, o)
        except Exception as e:
            print("ERR", slug, f, e)
    print(slug, sum(1 for _ in glob.glob(o + "/**/*", recursive=True)))

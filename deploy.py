#!/usr/bin/env python3
"""Upload the static site to Hostinger over FTPS. ALLOWLIST only (never build.py, check.py, .git, README).
Usage: python3 deploy.py --dry-run | python3 deploy.py
The FTP password is read from the project's .secrets folder (outside this repo); it is never stored here."""
import ftplib, io, os, sys

HOST, USER = "77.37.37.174", "u624526558.providencepropertyacquisitions.com"
SECRET = "/var/lib/freelancer/projects/40333782/.secrets/ppa_ftp_pass"
ROOT = os.path.dirname(os.path.abspath(__file__))
FILES = ["index.html", "privacy-policy.html", "terms.html", "risk-disclosure.html", "thank-you.html",
         "sitemap.xml", "robots.txt", "apple-touch-icon.png"]
DIRS = {"assets": (".css", ".js"), "fonts": (".woff2", ".css"), "img": (".jpg", ".webp", ".png")}
HTACCESS_BLOCK = ("# BEGIN PPA static site\n"
                  "DirectoryIndex index.html index.php\n"
                  "<FilesMatch \"\\.(html)$\">\nHeader set Cache-Control \"no-cache\"\n</FilesMatch>\n"
                  "# END PPA static site\n\n")

def allowlist():
    out = [f for f in FILES]
    for d, exts in DIRS.items():
        for base, _, files in os.walk(os.path.join(ROOT, d)):
            for f in sorted(files):
                if f.endswith(exts):
                    out.append(os.path.relpath(os.path.join(base, f), ROOT))
    return out

def main(dry):
    files = allowlist()
    for f in files:
        assert os.path.isfile(os.path.join(ROOT, f)), f
    print(f"{len(files)} files:", ", ".join(files[:8]), "...")
    if dry:
        for f in files: print("  would upload", f)
        return
    ftp = ftplib.FTP_TLS(HOST, timeout=60); ftp.login(USER, open(SECRET).read()); ftp.prot_p()
    made = set()
    for f in files:
        d = os.path.dirname(f)
        parts = d.split("/") if d else []
        for i in range(1, len(parts) + 1):
            p = "/".join(parts[:i])
            if p not in made:
                try: ftp.mkd(p)
                except ftplib.error_perm: pass
                made.add(p)
        with open(os.path.join(ROOT, f), "rb") as fh:
            ftp.storbinary("STOR " + f, fh)
    # .htaccess: prepend our block once, keep everything Hostinger/WordPress wrote
    buf = io.BytesIO(); ftp.retrbinary("RETR .htaccess", buf.write); cur = buf.getvalue().decode()
    if "# BEGIN PPA static site" not in cur:
        ftp.storbinary("STOR .htaccess", io.BytesIO((HTACCESS_BLOCK + cur).encode()))
        print(".htaccess: PPA block added")
    else:
        print(".htaccess: PPA block already present")
    ftp.quit(); print("uploaded", len(files), "files")

if __name__ == "__main__":
    main("--dry-run" in sys.argv)

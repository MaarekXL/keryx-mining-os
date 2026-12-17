#!/usr/bin/env python3
"""Signs a Keryx Mining OS release, so rigs accept it as an update. Run it on YOUR computer, never on GitHub.

Works with just Python (git is optional). Once (makes your signing key; keep the .key file and its password safe,
and make a backup):
    pip install cryptography
    python sign-release.py keygen
    -> upload the printed release-signing.pub to the repository folder bin/ (or commit it)

For every release (after the tag exists, e.g. v0.2.0, and VERSION in that tag says 0.2.0):
    python sign-release.py sign v0.2.0
    -> dist/keryx-mining-os-tools-0.2.0.tar.gz and .tar.gz.sig: upload both files to the GitHub release.

Rigs only install OS updates whose package is signed with the private key that belongs to bin/release-signing.pub.
The private key never goes to GitHub, so a hacked GitHub account alone cannot take over the rigs.
"""
import getpass
import io
import os
import subprocess
import sys
import tarfile
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(REPO, "bin", "release-signing.pub")
KEY = os.environ.get("KERYX_SIGNING_KEY", os.path.join(os.path.expanduser("~"), ".keryx", "keryx-release-signing.key"))
PUB_COPY = os.path.join(os.path.dirname(KEY), "release-signing.pub")
GITHUB_REPO = "neuralmarscore/keryx-mining-os"

try:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
except ImportError:
    sys.exit("Please install the helper package first:  pip install cryptography")


def keygen():
    if os.path.exists(KEY):
        sys.exit(f"There already is a key at {KEY}. Delete it first if you really want a new one "
                 "(rigs that trust the old key will then not accept updates any more).")
    pw = getpass.getpass("New password for the signing key: ")
    if len(pw) < 10 or pw != getpass.getpass("Repeat the password: "):
        sys.exit("Passwords differ or are shorter than 10 characters.")
    k = Ed25519PrivateKey.generate()
    os.makedirs(os.path.dirname(KEY), exist_ok=True)
    with open(KEY, "wb") as f:
        f.write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                serialization.BestAvailableEncryption(pw.encode())))
    try:
        os.chmod(KEY, 0o600)
    except OSError:
        pass
    pub = k.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    for path in [PUB_COPY] + ([PUB] if os.path.isdir(os.path.dirname(PUB)) else []):
        with open(path, "wb") as f:
            f.write(pub)
    print(f"Private key (keep secret, make a backup, never upload): {KEY}")
    print(f"Public key (upload this one to the repository folder bin/): {PUB_COPY}")


def _package(tag, ver, out):
    """The tagged source as a .tar.gz: from the local git checkout if there is one, else downloaded from GitHub."""
    try:
        inner = subprocess.run(["git", "-C", REPO, "show", f"{tag}:VERSION"], capture_output=True, text=True)
        if inner.returncode == 0:
            subprocess.run(["git", "-C", REPO, "archive", "--format=tar.gz", f"--prefix=keryx-mining-os-{ver}/", "-o", out, tag], check=True)
            return inner.stdout.strip()
    except OSError:
        pass                                       # no git installed
    url = f"https://codeload.github.com/{GITHUB_REPO}/tar.gz/refs/tags/{tag}"
    print(f"Downloading {url}")
    data = urllib.request.urlopen(url, timeout=120).read()
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        names = [m for m in t.getmembers() if m.name.count("/") == 1 and m.name.endswith("/VERSION")]
        inner = t.extractfile(names[0]).read().decode().strip() if names else ""
    with open(out, "wb") as f:
        f.write(data)
    return inner


def sign(tag):
    ver = tag[1:] if tag[:1] in "vV" else tag
    os.makedirs(os.path.join(os.getcwd(), "dist"), exist_ok=True)
    out = os.path.join(os.getcwd(), "dist", f"keryx-mining-os-tools-{ver}.tar.gz")
    inner = _package(tag, ver, out)
    if inner != ver:
        os.remove(out)
        sys.exit(f"VERSION in {tag} says {inner!r}, expected {ver!r}. Fix VERSION, then tag again.")
    with open(KEY, "rb") as f:
        key = serialization.load_pem_private_key(f.read(), getpass.getpass("Password of the signing key: ").encode())
    data = open(out, "rb").read()
    sig = key.sign(data)
    key.public_key().verify(sig, data)
    pub = key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    for known in (PUB, PUB_COPY):
        if os.path.exists(known) and open(known, "rb").read().strip() != pub.strip():
            sys.exit(f"This key does not match {known}. Rigs would refuse the update.")
    with open(out + ".sig", "wb") as f:
        f.write(sig)
    print(f"Signed. Upload both files to the GitHub release {tag}:\n  {out}\n  {out}.sig")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "keygen":
        keygen()
    elif len(sys.argv) >= 3 and sys.argv[1] == "sign":
        sign(sys.argv[2])
    else:
        print(__doc__)

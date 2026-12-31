"""Download the licence texts (10 MB) from PyPI into data/pkg, and check the file is the one that was measured."""
import hashlib
import io
import json
import tarfile
import urllib.request
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"
SHA = "1ded85f7c1bf148f6c9ed1907e555fb046cc31f495122f8a02e202b719999177"
info = json.load(urllib.request.urlopen("https://pypi.org/pypi/licensedcode-data/33.0.0/json"))
url = next(u["url"] for u in info["urls"] if u["digests"]["sha256"] == SHA)
raw = urllib.request.urlopen(url).read()
assert hashlib.sha256(raw).hexdigest() == SHA, "not the file that was measured"
(DATA / "pkg").mkdir(parents=True, exist_ok=True)
tarfile.open(fileobj=io.BytesIO(raw)).extractall(DATA / "pkg", filter="data")
print("ready", len(raw))

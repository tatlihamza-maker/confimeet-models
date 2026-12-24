"""Modelleri asıl kaynağından indirir, SHA-256 özetini doğrular ve bu deponun "modeller" sürümüne yükler."""
import hashlib, json, os, subprocess, urllib.request
CHUNK, TAG = 1_900_000_000, "modeller"
sh = lambda *a: subprocess.run(a, check=True)
if subprocess.run(["gh", "release", "view", TAG], capture_output=True).returncode:
    sh("gh", "release", "create", TAG, "--title", "Model dosyaları", "--notes", "ConfiMeet uygulamasının kullandığı açık lisanslı modellerin birebir kopyaları. Kaynaklar ve lisanslar README dosyasındadır.")
var = {a["name"]: a["size"] for a in json.loads(subprocess.run(["gh", "release", "view", TAG, "--json", "assets"], check=True, capture_output=True, text=True).stdout)["assets"]}
liste = json.load(open("modeller.json"))
for m in liste["dosyalar"]:
    ad = f"{m['sha256'][:12]}-{m['ad']}"; n = -(-m["boyut"] // CHUNK)
    adlar = [ad + (f".{k}" if n > 1 else "") for k in range(n)]; boy = [min(CHUNK, m["boyut"] - k * CHUNK) for k in range(n)]
    if all(var.get(a) == b for a, b in zip(adlar, boy)): print("zaten var", ad); continue
    ozet, top, out = hashlib.sha256(), 0, None
    with urllib.request.urlopen(urllib.request.Request(m["adres"], headers={"User-Agent": "confimeet"})) as r:
        for k, b in enumerate(boy):
            with open(adlar[k], "wb") as f:
                left = b
                while left:
                    x = r.read(min(1 << 20, left))
                    if not x: raise SystemExit(f"{ad}: yarıda kesildi")
                    f.write(x); ozet.update(x); left -= len(x)
        if r.read(1): raise SystemExit(f"{ad}: beklenenden büyük")
    if ozet.hexdigest() != m["sha256"]: raise SystemExit(f"{ad}: özet tutmuyor")
    sh("gh", "release", "upload", TAG, *adlar, "--clobber"); print("yüklendi", ad)
    for a in adlar: os.remove(a)
# Uygulamaların okuduğu liste en son yüklenir: listede görünen her dosya o anda depodadır
kat = f"katalog-{liste['kusak']}.json"; json.dump(liste, open(kat, "w"), indent=1)
sh("gh", "release", "upload", TAG, kat, "--clobber"); print("yayımlandı", kat, "sürüm", liste["surum"])

"""Haftalık denetim. 1) Depodaki kopyalar modeller.json ile aynı mı? 2) Asıl kaynakta daha yeni dosya var mı? 3) Aynı ailelerden yeni model çıktı mı?
Bulguları rapor.md dosyasına yazar; bulgu yoksa dosya oluşmaz. Hiçbir modeli kendiliğinden değiştirmez: yeni model önce ölçülür."""
import json, os, re, subprocess, sys, urllib.parse, urllib.request
CHUNK, HF = 1_900_000_000, "https://huggingface.co"
AILELER = [("litert-community", "gemma"), ("Qwen", "ASR"), ("openai", "whisper"), ("csukuangfj", "sherpa-onnx-whisper"), ("pyannote", "segmentation")]
def al(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "confimeet"}), timeout=60) as r: return json.load(r)
def kopyalar(liste, dosyalar):
    """dosyalar: ad -> (boyut, sha256 ya da None)"""
    for m in liste:
        n = -(-m["boyut"] // CHUNK); ad = f"{m['sha256'][:12]}-{m['ad']}"
        for k in range(n):
            a = ad + (f".{k}" if n > 1 else ""); b = min(CHUNK, m["boyut"] - k * CHUNK); d = dosyalar.get(a)
            if d is None: yield f"Depoda eksik: `{a}`"
            elif d[0] != b: yield f"Boyutu yanlış: `{a}`"
            elif n == 1 and d[1] and d[1] != m["sha256"]: yield f"İçeriği değişmiş: `{a}`"
def kaynak(m, getir=al):
    """Asıl kaynağın bugünkü dosyası sabitlenenle aynı mı?"""
    x = re.match(HF + r"/([^/]+/[^/]+)/resolve/(\w+)/(.+)", m["adres"])
    if not x: return None
    yol = x[3]; klasor = os.path.dirname(yol)
    for f in getir(f"{HF}/api/models/{x[1]}/tree/main" + (f"/{urllib.parse.quote(klasor)}" if klasor else "")):
        if f["path"] == yol:
            oz = (f.get("lfs") or {}).get("oid")
            return None if (oz == m["sha256"] if oz else f["size"] == m["boyut"]) else f"Kaynakta yeni dosya var: `{m['ad']}` ({x[1]})"
    return f"Kaynaktan kaldırılmış: `{m['ad']}` ({x[1]})"
def yeniler(bilinen, getir=al):
    for yazar, ara in AILELER:
        for m in getir(f"{HF}/api/models?author={yazar}&search={ara}&sort=createdAt&direction=-1&limit=100"):
            if m["id"] not in bilinen: yield m["id"]
if __name__ == "__main__":
    liste = json.load(open("modeller.json"))["dosyalar"]; bulgu = []
    r = json.loads(subprocess.run(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/releases/tags/modeller"], check=True, capture_output=True, text=True).stdout)
    bulgu += kopyalar(liste, {a["name"]: (a["size"], (a.get("digest") or "").removeprefix("sha256:") or None) for a in r["assets"]})
    for m in liste:
        try: s = kaynak(m)
        except Exception as e: s = f"Kaynağa bakılamadı: `{m['ad']}` ({e})"
        if s: bulgu.append(s)
    ilk = not os.path.exists("bilinen.json"); bilinen = set() if ilk else set(json.load(open("bilinen.json")))
    try: yeni = sorted(set(yeniler(bilinen)))
    except Exception as e: yeni = []; bulgu.append(f"Yeni modellere bakılamadı ({e})")
    json.dump(sorted(bilinen | set(yeni)), open("bilinen.json", "w"), indent=0)
    if not ilk: bulgu += [f"Yeni aday: [{y}]({HF}/{y})" for y in yeni]
    if bulgu: open("rapor.md", "w").write("Haftalık model denetimi:\n\n" + "\n".join("- " + b for b in bulgu) + "\n\nYeni model uygulamaya ancak doğruluğu ölçüldükten sonra alınır.\n")
    print("\n".join(bulgu) or "Dosyalar tam, doğru ve güncel.")

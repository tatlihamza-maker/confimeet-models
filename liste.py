"""Models.kt içindeki Catalog'dan modeller.json üretir. Kullanım: python3 liste.py <Models.kt> > modeller.json"""
import json, re, sys
s = open(sys.argv[1], encoding="utf-8").read(); HF = "https://huggingface.co"
n = lambda x: int(x.replace("_", "")); out = []
gpu = re.search(r'GPU = "(\w+)"', s)[1]; tokens = re.search(r'TOKENS = "(\w+)"', s)[1]
for m in re.finditer(r'= hf\("([^"]+)", "([^"]+)", (?:"(\w+)"|GPU), "([^"]+)", ([\d_]+), "(\w+)"\)', s):
    out.append((m[1], f"{HF}/{m[2]}/resolve/{m[3] or gpu}/{m[4]}", n(m[5]), m[6]))
m = re.search(r'= Item\("([^"]+)", "([^"]+)", ([\d_]+), "(\w+)"\)', s); out.append((m[1], m[2], n(m[3]), m[4]))
for m in re.finditer(r'= whisper\("(\w+)", "(\w+)", ([\d_]+), "(\w+)", ([\d_]+), "(\w+)"\)', s):
    b = f"{HF}/csukuangfj/sherpa-onnx-whisper-{m[1]}/resolve/{m[2]}/{m[1]}-"
    for f, z, h in (("encoder.int8.onnx", n(m[3]), m[4]), ("decoder.int8.onnx", n(m[5]), m[6]), ("tokens.txt", 816730, tokens)): out.append((f"{m[1]}-{f}", b + f, z, h))
k = lambda ad: int(re.search(rf"const val {ad} = (\d+)", s)[1])
json.dump(dict(kusak=k("KIND"), surum=k("REVISION"), dosyalar=[dict(ad=a, adres=u, boyut=b, sha256=h) for a, u, b, h in out]), sys.stdout, indent=1)

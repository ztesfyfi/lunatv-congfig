from flask import Flask, request, jsonify, render_template
import base58, json, hashlib, requests, traceback, logging
from urllib.parse import urlparse

app = Flask(__name__)

def parse_payload(value):
    if isinstance(value, (dict, list)):
        return value, "JSON"
    if not isinstance(value, str) or not value.strip():
        raise ValueError("内容为空")
    raw = value.strip()
    try:
        return json.loads(raw), "JSON"
    except Exception:
        pass
    try:
        decoded = base58.b58decode("".join(raw.split()))
        return json.loads(decoded.decode("utf-8-sig").strip()), "Base58"
    except Exception as e:
        raise ValueError("无法识别为 JSON 或 Base58 JSON：" + str(e))

def fetch_source(url):
    u = urlparse(url)
    if u.scheme not in ("http", "https") or not u.netloc:
        raise ValueError("仅支持 HTTP/HTTPS 源地址")
    r = requests.get(url, timeout=20, headers={"User-Agent":"LunaTV-JSON-Tool/1.0"})
    r.raise_for_status()
    if len(r.content) > 20 * 1024 * 1024:
        raise ValueError("源文件超过 20 MB")
    return r.text

def stable_key(item):
    if isinstance(item, dict):
        for fields in (("key","api"),("api",),("name","api"),("name","key"),("name",)):
            vals = tuple(str(item.get(k,"")).strip().lower() for k in fields)
            if all(vals):
                return "site:" + "|".join(vals)
    canonical = json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",",":"))
    return "json:" + hashlib.sha256(canonical.encode()).hexdigest()

def merge_values(a, b, path="$", stats=None):
    if stats is None:
        stats = {"added":0,"duplicates":0,"conflicts":[]}
    if isinstance(a, dict) and isinstance(b, dict):
        out = dict(a)
        for k,v in b.items():
            out[str(k)] = merge_values(out[str(k)], v, path + "." + str(k), stats) if str(k) in out else v
        return out
    if isinstance(a, list) and isinstance(b, list):
        out = list(a)
        seen = {stable_key(x) for x in out}
        for x in b:
            key = stable_key(x)
            if key in seen:
                stats["duplicates"] += 1
            else:
                out.append(x); seen.add(key); stats["added"] += 1
        return out
    if a == b:
        return a
    stats.setdefault("conflicts",[]).append(path)
    return a

def validate(data):
    errors, warnings = [], []
    stats = {"site_count":0,"duplicates":0}
    if not isinstance(data, dict):
        errors.append("JSON 顶层应为对象，当前为 " + type(data).__name__)
        return {"valid":False,"errors":errors,"warnings":warnings,"stats":stats}
    sites = data.get("sites")
    if sites is None:
        warnings.append("未发现 sites 数组；按通用 JSON 处理")
    elif not isinstance(sites, list):
        errors.append("sites 字段必须是数组")
    else:
        stats["site_count"] = len(sites)
        seen = set()
        for i,s in enumerate(sites):
            if not isinstance(s, dict):
                errors.append(f"sites[{i}] 不是对象"); continue
            if not s.get("name"): warnings.append(f"sites[{i}] 缺少 name")
            if not s.get("api"): warnings.append(f"sites[{i}] 缺少 api")
            k = stable_key(s)
            if k in seen:
                stats["duplicates"] += 1
                warnings.append(f"sites[{i}] 疑似重复：{s.get('name','无名称')}")
            seen.add(k)
            api = s.get("api")
            if api and not str(api).startswith(("http://","https://")):
                warnings.append(f"sites[{i}] api 不是 HTTP(S)")
    try:
        json.dumps(data,ensure_ascii=False,allow_nan=False)
    except Exception as e:
        errors.append("JSON 序列化失败：" + str(e))
    return {"valid":not errors,"errors":errors,"warnings":warnings,"stats":stats}

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/convert")
def convert():
    body = request.get_json(silent=True) or {}
    try:
        source = fetch_source(body["url"]) if body.get("url") else body.get("source","")
        data, kind = parse_payload(source)
        report = validate(data)
        return jsonify(ok=True,detected=kind,data=data,json_text=json.dumps(data,ensure_ascii=False,indent=2),validation=report)
    except Exception as e:
        return jsonify(ok=False,error=str(e)),400

@app.post("/api/merge")
def merge():
    body = request.get_json(silent=True) or {}
    try:
        a,_ = parse_payload(body.get("source1",""))
        b,_ = parse_payload(body.get("source2",""))
        stats = {"added":0,"duplicates":0,"conflicts":[]}
        merged = merge_values(a, b, "$", stats)
        report = validate(merged)
        return jsonify(ok=True,data=merged,json_text=json.dumps(merged,ensure_ascii=False,indent=2),merge_stats=stats,validation=report)
    except Exception as e:
        app.logger.exception("JSON merge failed")
        return jsonify(ok=False,error=str(e)),400

@app.post("/api/validate")
def validate_api():
    body = request.get_json(silent=True) or {}
    try:
        data,_ = parse_payload(body.get("source",""))
        return jsonify(ok=True,data=validate(data))
    except Exception as e:
        return jsonify(ok=False,error=str(e)),400

@app.get("/health")
def health():
    return jsonify(status="ok")

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=8080)

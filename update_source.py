import json, os, re, urllib.request

APPS = [
    # repo, name, bundleID, subtitle, minOS
    ("Facet", "Facet", "com.huami.facet", "iOS 钱包卡面、状态栏与系统自定义工具", "16.0"),
    ("GestaltX", "GestaltX", "com.huami.gestultx", "MobileGestalt 编辑器：区域码、设备预设、备份", "26.0"),
    ("Awe", "Awe", "com.huami.awe", "第三方抖音客户端", "26.0"),
    ("mloc", "MLoc", "com.huami.mloc", "设备定位模拟（gs-loc MITM）", "26.0"),
    ("orca-ios", "Orca iOS", "com.thm.orcaios", "Orca 的 iPhone 客户端（社区维护）", "26.0"),
    ("DarkSpeed", "DarkSpeed", "com.huami.darkspeed", "huami1314 的 iOS 工具", "16.0"),
    ("BattLab", "BattLab", "com.huami.battlab", "手机电池底层遥测体检，纯只读分析系统日志", "16.0"),
    ("WCLab", "微信实验室", "com.huami.wclab", "微信实验室", "16.0"),
]

def api(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "huami1314-source-updater",
        **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {}),
    })
    return json.load(urllib.request.urlopen(req, timeout=30))

try:
    old = {a["bundleIdentifier"]: a for a in json.load(open("huami1314-source.json"))["apps"]}
except Exception:
    old = {}

apps = []
for repo, name, bid, desc, minos in APPS:
    try:
        rel = api(f"https://api.github.com/repos/huami1314/{repo}/releases/latest")
    except Exception as e:
        print(repo, "keep old:", e)
        if bid in old: apps.append(old[bid])
        continue
    ipa = next((a for a in rel["assets"] if a["name"].endswith(".ipa")), None)
    if not ipa:
        print(repo, "no ipa, keep old")
        if bid in old: apps.append(old[bid])
        continue
    tag = rel["tag_name"].lstrip("v")
    m = re.match(r"([\d.]+)(?:-(\d+))?$", tag)
    version, build = (m.group(1), m.group(2) or "1") if m else (tag, "1")
    apps.append({
        "name": name, "bundleIdentifier": bid, "developerName": "huami",
        "subtitle": desc, "localizedDescription": desc,
        "iconURL": "https://avatars.githubusercontent.com/u/99124359?v=4",
        "tintColor": "#7C5CFF", "category": "utilities",
        "versions": [{
            "version": version, "buildVersion": build,
            "date": rel["published_at"][:10],
            "downloadURL": ipa["browser_download_url"],
            "size": ipa["size"], "minOSVersion": minos,
        }],
        "appPermissions": {"entitlements": [], "privacy": {}},
    })
    print(name, version, ipa["name"])

source = {
    "name": "huami1314 作品源",
    "identifier": "com.huami1314.source",
    "subtitle": "huami1314 在 GitHub 发布的可侧载 iOS 应用，自动跟踪更新",
    "description": "Facet、GestaltX、Awe、MLoc 等应用的源，安装包直链 GitHub Releases，每日自动检查作者更新。",
    "iconURL": "https://avatars.githubusercontent.com/u/99124359?v=4",
    "website": "https://github.com/huami1314",
    "tintColor": "#7C5CFF",
    "apps": apps, "news": [],
}
if not apps:
    raise SystemExit("no apps fetched, keep existing source unchanged")
with open("huami1314-source.json", "w") as f:
    json.dump(source, f, ensure_ascii=False, indent=2)
print("apps:", len(apps))

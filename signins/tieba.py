import os
import re
import time
import requests

NAME = "百度贴吧"


def sign():
    cookie = os.environ.get("BAIDU_COOKIE", "").strip().strip('"').strip()
    if not cookie or "改成" in cookie:
        return f"{NAME}: 未配置 Cookie，跳过"
    s = requests.Session()
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Cookie": cookie,
        "Referer": "https://tieba.baidu.com/",
    })
    tbs = s.get("https://tieba.baidu.com/dc/common/tbs", timeout=20).json()
    if not tbs.get("is_login"):
        raise RuntimeError(f"{NAME}: Cookie 失效（未登录）BDUSS={'BDUSS=' in cookie} STOKEN={'STOKEN=' in cookie} len={len(cookie)}")
    tbs_val = tbs["tbs"]
    # 关注的吧列表
    forums = []
    for pn in range(1, 10):
        html = s.get(f"https://tieba.baidu.com/f/like/mylike?&pn={pn}", timeout=20).text
        names = re.findall(r'href="/f\?kw=([^"&]+)"', html)
        from urllib.parse import unquote
        page = [unquote(n) for n in names]
        new = [n for n in page if n not in forums]
        if not new:
            break
        forums += new
    if not forums:
        return f"{NAME}: 没有关注的贴吧"
    ok = already = fail = 0
    for kw in forums:
        r = s.post("https://tieba.baidu.com/sign/add",
                   data={"ie": "utf-8", "kw": kw, "tbs": tbs_val}, timeout=20)
        try:
            data = r.json()
        except Exception:
            fail += 1
            continue
        if data.get("no") == 0:
            ok += 1
        elif "已签" in str(data.get("error", "")) or data.get("no") == 1101:
            already += 1
        else:
            fail += 1
        time.sleep(0.5)
    result = f"{NAME}: 共{len(forums)}个吧，签到成功{ok}，已签{already}，失败{fail}"
    if fail and not (ok or already):
        raise RuntimeError(result)
    return result

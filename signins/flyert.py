import os
import re
import requests

NAME = "飞客茶馆"
BASE = "https://www.flyert.com.cn"
ACS = "https://acs.flyert.com.cn"
LOGIN_URL = (
    ACS + "/login?client=flyert&return_to="
    "https%3A%2F%2Facs.flyert.com.cn%2Flegacy%2Freturn%3Freturn_to%3D%252F"
)


def _formhash(html):
    m = re.search(r'name="formhash" value="([0-9a-f]+)"', html)
    if not m:
        m = re.search(r"formhash=([0-9a-f]+)", html)
    return m.group(1) if m else None


def _sign_once():
    username = os.environ.get("FLYERT_USERNAME", "")
    password = os.environ.get("FLYERT_PASSWORD", "")
    if not username or not password:
        return f"{NAME}: 未配置账号，跳过"
    cookie = os.environ.get("FLYERT_COOKIE", "").strip().strip('"').strip("'")
    s = requests.Session()
    if cookie and "改成" not in cookie:
        s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36", "Cookie": cookie})
        r = s.get(f"{BASE}/plugin.php?id=k_misign:sign", timeout=(5, 15))
        r.encoding = "gbk"
        if r.status_code == 403:
            raise RuntimeError(f"{NAME}: Cookie模式仍403，出口被拦")
        if "退出" not in r.text:
            raise RuntimeError(f"{NAME}: Cookie失效，请重新复制")
        if "今日已签" in r.text or "已签到" in r.text:
            return f"{NAME}: 今天已经签到过了"
        fh = _formhash(r.text)
        if not fh:
            raise RuntimeError(f"{NAME}: 签到页没拿到 formhash")
        r = s.get(f"{BASE}/plugin.php?id=k_misign:sign&operation=qiandao&formhash={fh}&from=insign&is_ajax=1", timeout=(5, 15))
        r.encoding = "gbk"
        if "签到成功" in r.text:
            return f"{NAME}: 签到成功"
        if "已签" in r.text:
            return f"{NAME}: 今天已经签到过了"
        raise RuntimeError(f"{NAME}: 签到返回异常：{r.text[:120]}")
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/124.0 Safari/537.36",
    })
    # 1. 飞客统一登录页（acs），拿 CSRF
    r = s.get(LOGIN_URL, timeout=(5, 15))
    m = re.search(r'name="_csrf" value="([^"]+)"', r.text)
    if not m:
        raise RuntimeError(f"{NAME}: 登录页没拿到 CSRF，可能被拦截")
    # 2. 密码登录（跟随跳转回论坛）
    r = s.post(
        ACS + "/login",
        data={"_csrf": m.group(1), "username": username,
              "cc": "86" if re.fullmatch(r"1\d{10}", username) else "",
              "password": password},
        headers={"Referer": LOGIN_URL},
        timeout=(5, 15),
    )
    if "密码" in r.text and ("错误" in r.text or "不正确" in r.text):
        raise RuntimeError(f"{NAME}: 账号或密码错误")
    # 3. 打开签到页确认登录状态
    r = s.get(f"{BASE}/plugin.php?id=k_misign:sign", timeout=(5, 15))
    r.encoding = "gbk"
    if "退出" not in r.text:
        raise RuntimeError(
            f"{NAME}: 登录未成功 status={r.status_code} len={len(r.text)} "
            f"cookies={sorted(s.cookies.get_dict())} head={r.text[:200]!r}")
    if "今日已签" in r.text or "已签到" in r.text:
        return f"{NAME}: 今天已经签到过了"
    fh = _formhash(r.text)
    if not fh:
        raise RuntimeError(f"{NAME}: 签到页没拿到 formhash")
    # 4. 执行签到
    r = s.get(
        f"{BASE}/plugin.php?id=k_misign:sign&operation=qiandao"
        f"&formhash={fh}&from=insign&is_ajax=1",
        timeout=(5, 15),
    )
    r.encoding = "gbk"
    if "签到成功" in r.text:
        return f"{NAME}: 签到成功"
    if "已签" in r.text:
        return f"{NAME}: 今天已经签到过了"
    raise RuntimeError(f"{NAME}: 签到返回异常：{r.text[:120]}")


def sign():
    import time
    last = None
    for attempt in range(3):
        try:
            return _sign_once()
        except Exception as e:
            last = e
            print(f'{NAME}: 第{attempt+1}次失败 {e}', flush=True)
            if attempt < 2:
                time.sleep(10)
    raise last

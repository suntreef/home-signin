import os
import requests

NAME = "腾讯视频VIP"


def sign():
    cookie = os.environ.get("TENCENT_COOKIE", "").strip().strip('"').strip()
    if not cookie or "改成" in cookie:
        return f"{NAME}: 未配置 Cookie，跳过"
    headers = {
        "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15",
        "Referer": "https://film.video.qq.com/x/grade/",
        "Cookie": cookie,
    }
    r = requests.get(
        "https://vip.video.qq.com/rpc/trpc.new_task_system.task_system.TaskSystem/CheckIn?rpc_data={}",
        headers=headers, timeout=20,
    )
    try:
        data = r.json()
    except Exception:
        raise RuntimeError(f"{NAME}: 返回非JSON HTTP {r.status_code} {r.text[:80]}")
    code = data.get("ret")
    if code == 0:
        score = data.get("check_in_score", "")
        return f"{NAME}: 签到成功" + (f"（+{score}V力值）" if score != "" else "")
    if code == -2002:
        return f"{NAME}: 今天已经签到过了"
    raise RuntimeError(f"{NAME}: 签到失败 ret={code} {str(data)[:120]}")

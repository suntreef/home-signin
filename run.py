import os
import socket
import time
from datetime import datetime
from urllib.parse import urlparse

import requests

_proxy = os.environ.get('PROXY', '').strip()
if _proxy and '你的' not in _proxy:
    os.environ['http_proxy'] = _proxy
    os.environ['https_proxy'] = _proxy
    os.environ['no_proxy'] = 'baidu.com,qq.com,video.qq.com'

from signins import flyert, tieba, tencent_video
from notify import notify

# 签到模块列表：以后新增签到在 signins/ 下加模块并加到这里
MODULES = [flyert, tieba, tencent_video]
notified = set()  # (模块名, 日期) 当天只通知一次


def self_check():
    # 启动自检：出口 IP / DNS / 代理环境 / 主站连通性，只打日志不影响签到
    # 用来定位 NAS 是否走了代理或 fake-ip DNS（198.18.x.x）
    ts = datetime.now().strftime('%F %T')
    proxies = []
    for key in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY",
                "http_proxy", "https_proxy", "all_proxy"):
        val = os.environ.get(key, "")
        if val:
            p = urlparse(val if "://" in val else "//" + val)
            proxies.append(f"{key}={p.hostname}:{p.port}")
    print(ts, "自检 代理环境:", "; ".join(proxies) if proxies else "无", flush=True)
    egress = "获取失败"
    for url in ("https://api.ipify.org", "https://myip.ipip.net", "http://ip.3322.net"):
        try:
            egress = requests.get(url, timeout=5).text.strip()[:80]
            break
        except Exception:
            continue
    print(ts, "自检 出口IP:", egress, flush=True)
    for host in ("www.flyert.com.cn", "acs.flyert.com.cn",
                 "tieba.baidu.com", "vip.video.qq.com"):
        try:
            ips = sorted({info[4][0] for info in socket.getaddrinfo(host, 443)})
        except Exception as e:
            print(ts, f"自检 DNS {host}: 解析失败 {e}", flush=True)
            continue
        start = time.time()
        try:
            with socket.create_connection((host, 443), timeout=5):
                tcp = f"TCP通 {(time.time() - start) * 1000:.0f}ms"
        except Exception as e:
            tcp = f"TCP不通 {type(e).__name__}"
        print(ts, f"自检 {host}: {','.join(ips)} {tcp}", flush=True)


print(datetime.now().strftime('%F %T'), 'home-signin 启动，模块:', [m.NAME for m in MODULES], flush=True)
try:
    self_check()
except Exception as e:
    print(datetime.now().strftime('%F %T'), "自检异常（不影响签到）-", e, flush=True)
while True:
    for mod in MODULES:
        now = datetime.now()
        print(now.strftime('%F %T'), f'{mod.NAME}: 开始签到...', flush=True)
        try:
            result = mod.sign()
            print(now.strftime("%F %T"), result, flush=True)
            key = (mod.NAME, now.strftime("%F"))
            if key not in notified:
                notified.add(key)
                try:
                    print(now.strftime("%F %T"), notify(f"【签到通知】{result}", f"{result}\n时间：{now:%F %T}（中国时间）"), flush=True)
                except Exception as e:
                    print(now.strftime("%F %T"), "通知邮件失败 -", e, flush=True)
        except Exception as e:
            print(now.strftime("%F %T"), f"{mod.NAME}: 失败 -", e, flush=True)
    # 每小时检查一次：跨天后 1 小时内完成新一天签到，已签自动跳过
    time.sleep(3600)

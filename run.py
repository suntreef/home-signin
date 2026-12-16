import time
from datetime import datetime
from signins import flyert, tieba, tencent_video
from notify import notify

# 签到模块列表：以后新增签到在 signins/ 下加模块并加到这里
MODULES = [flyert, tieba, tencent_video]
notified = set()  # (模块名, 日期) 当天只通知一次

print(datetime.now().strftime('%F %T'), 'home-signin 启动，模块:', [m.NAME for m in MODULES], flush=True)
while True:
    all_ok = True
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
            all_ok = False
            print(now.strftime("%F %T"), f"{mod.NAME}: 失败 -", e, flush=True)
    # 每小时检查一次：跨天后 1 小时内完成新一天签到，已签自动跳过
    time.sleep(3600)

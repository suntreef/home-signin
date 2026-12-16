import time
from datetime import datetime
from signins import flyert

# 成功后每 6 小时检查一次；失败每小时重试
while True:
    try:
        print(datetime.now().strftime("%F %T"), flyert.sign(), flush=True)
        time.sleep(6 * 3600)
    except Exception as e:
        print(datetime.now().strftime("%F %T"), "失败 -", e, flush=True)
        time.sleep(3600)

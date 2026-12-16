# home-signin 家庭签到合集

放在家里 NAS（家庭 IP）跑的每日签到合集，模块化：以后新增签到在 `signins/` 下加模块即可。
当前模块：飞客茶馆（机房 IP 被拦截，必须家庭 IP）。
每 6 小时检查一次，已签自动跳过，失败每小时重试。时间均为中国时间。

## 部署（飞牛 NAS）
Docker → Compose → 新建项目，粘贴 docker-compose.yml，只改账号密码，启动。
镜像：`ghcr.io/suntreef/home-signin:latest`（amd64/arm64），不用上传文件。

## 邮件通知（可选）
签到成功后每天发一封通知邮件（默认发到哆啦B梦邮箱 fjj@muse.ai）。
在 compose 里填 SMTP_HOST / SMTP_USER / SMTP_PASS 启用（QQ邮箱：smtp.qq.com + 授权码）。

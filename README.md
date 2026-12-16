# 飞客茶馆自动签到

家庭 IP 部署（飞牛 NAS 等），每 6 小时检查一次，已签自动跳过，失败每小时重试。时间均为中国时间。

## 部署（飞牛 NAS）
1. Docker → Compose → 新建项目，粘贴仓库里的 docker-compose.yml
2. 把 FLYERT_USERNAME / FLYERT_PASSWORD 改成自己的飞客账号密码（只存在本地）
3. 启动，看容器 flyert-signin 日志出现「签到成功」或「今天已经签到过了」即正常

镜像：`ghcr.io/suntreef/flyert-signin:latest`（amd64/arm64）
注意：飞客网站拦截机房 IP，不要部署在云服务器/GitHub Actions。

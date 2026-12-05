# CloudMeet 149 专用 Compose 配置设计

## 意图

为部署到 `149.104.22.198`、公网域名 `meet.stevenzxs.cn` 的实例提供独立 Compose 与 Caddy 配置，减少部署时需要填写的非秘密参数，同时不改变通用部署文件。

## 目标与非目标

- 新增 `deploy/compose-149.yaml`，应用服务使用仓库名作为 Compose 服务名。
- 固定 `PUBLIC_URL=https://meet.stevenzxs.cn`、JVB 公网媒体地址 `149.104.22.198` 和媒体 UDP 端口 `10000`。
- 镜像引用和运行密钥继续使用环境变量；不将密钥写入仓库。
- 新增 `deploy/Caddyfile-149`，其代理上游使用新服务名，匹配专用 Compose。
- 保留现有 `deploy/compose.yaml` 及其他文件不变。
- 不执行服务器部署或连接目标主机。

## 方案

1. 只新增 Compose 文件：变更最小，但当前 Caddyfile 上游仍指向旧服务名，专用栈可能无法启动。
2. 新增专用 Compose 与专用 Caddyfile（选定）：文件范围仅包含这两个新增文件，路由服务名保持一致，现有通用配置不受影响。

## 约束与验证

- 七个应用服务名为 `cloudmeet-gateway`、`cloudmeet-app-web`、`cloudmeet-api`、`cloudmeet-web`、`cloudmeet-prosody`、`cloudmeet-jicofo`、`cloudmeet-jvb`；`api-postgres` 不变。
- Caddy 业务上游指向 `cloudmeet-app-web:80` 和 `cloudmeet-web:8000`，内部代理上游指向 `cloudmeet-api:9000`。
- Compose 必须通过 Docker Compose 配置解析；验证使用仅限本地的占位镜像及秘密值。
- 核验 Compose 与 Caddyfile 的所有服务 DNS 引用一致；只允许新增上述两个文件。

## 尚留给实现者

按 `deploy/compose.yaml` 的当前运行配置复制到专用文件，仅替换固定部署参数、服务键/DNS 引用和 Caddyfile 挂载路径；不对其他运行参数作无关调整。

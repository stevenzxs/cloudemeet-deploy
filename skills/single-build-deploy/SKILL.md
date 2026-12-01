---
name: cloudmeet-single-build-deploy
description: Use when rebuilding and publishing one CloudMeet server service as a patch release and updating that service on an authorized server. Triggers on "单服务热修复", "单服务重新构建发布并部署", "CloudMeet 单服务 patch", or requests to publish and deploy one of gateway, app-web, api, jitsi-mgr, web, prosody, jicofo, or jvb. Reuses build-single.yml; never allocates a new joint rN. Keep publish and deployment authorization separate.
---

# CloudMeet 单服务 Patch 构建、发布与部署

仅处理八个服务端服务：`gateway`、`app-web`、`api`、`jitsi-mgr`、`web`、`prosody`、`jicofo`、`jvb`。本技能以已发布 joint 批次为基线，通过 `patch.N` 身份新增单服务镜像和 Release，再按单独授权更新指定服务器上的同一服务。

本技能是操作流程，不构成额外授权。GitHub Release 发布和目标服务器更新是两个独立终点，必须分别得到用户明确授权。当前 `build-single.yml` 还暴露 electron/android 分支及其构建辅助工具；本技能不承接客户端请求，也不因该 workflow 存在客户端分支就选择或发布客户端目标。

## 不可变边界

- 不分配新的 joint `rN`；patch 编号 `N` 由 `tools/patch_release.py` 从发布记录推导，禁止手填、猜测或回收。
- 新身份使用 `<server-baseline>-r<base_revision>-patch.<N>`；不覆盖基础 Release、GHCR tag、已发布 patch 或版本记录。
- 仅构建目标服务。`jitsi-mgr` 是容器镜像服务，不等同于独立管理前端静态资产。
- 不更新其他 Compose 服务，不删除数据、卷或镜像，不执行完整升级、清理或自动回滚。
- `skills/server-build-deploy/` 与 `.github/workflows/build-server.yml` 属于独立的八服务完整发布链路；本技能不得修改或绕开它们。
- Safety boundary: do not update other services, delete data or volumes, run a full-stack Compose operation, or roll back automatically.

## 阶段 A：构建与发布

### 前置核验

1. 确认请求目标严格属于上述八个服务之一；electron/android 一律停止，不从这个服务端技能扩展目标。
2. 在部署仓库工作区核对 `main`、干净状态和 `origin/main` 同步，记录完整 `material_commit`。不得在有未提交改动时切换分支或覆盖工作区。
3. 确认 `base_revision` 指向已发布 joint 批次，且 `skills/server-build-deploy/config/version-policy.json` 的 `current_revision` 不小于基线；该文件仅由本技能读取，不得改写。所选服务的基础 Release 与 GHCR tag/digest 证据必须存在。
4. 确认本技能 `sources.json` 中目标服务源码 SHA 是已审查的固定提交，并已包含在 `material_commit`。不要用工作分支 HEAD、浮动 tag 或未经审查的新 SHA 替代。
5. 核对 workflow 文件及其输入，尤其是 `expected_tls_mode`、`expected_origin`、`architecture` 和 `publish_images`。TLS/origin 需符合用户已批准的部署入口；服务架构须与目标服务器匹配。

### 执行与授权

1. 仅用 `.github/workflows/build-single.yml` 的 `workflow_dispatch`，填写 `base_revision`、八服务之一的 `target`、`expected_tls_mode`、`expected_origin`、`material_commit`、`architecture`。
2. 预检或仅构建时令 `publish_images=false`。只有用户明确授权本次 GHCR/Release 发布时，才令 `publish_images=true`；不得将“部署”理解为同时授权发布。
3. 由 workflow 的 `version` job 检查基础批次证据并生成 patch assignment；检查 `build-server` 仅构建所选服务，artifact 属于同一 Run/attempt 且保留构建证据。
4. 发布前验证目标、源码提交、workflow/material SHA、架构、归档摘要、镜像元数据和 assignment 均相符；已存在的目标 tag/Release、任何校验错误或不确定的缺失性检测都必须停止，不能覆盖重试。
5. 发布后记录并核验 Run URL/ID、attempt、patch Release、镜像 digest、架构、源 SHA 和资产 SHA256。部署输入必须使用该次 Run 已核验的镜像 digest，不以可变 tag 代替。

## 阶段 B：仅更新指定服务器服务

构建发布完成不代表已获服务器授权。开始任何写操作之前，必须另行确认用户明确要求部署，并确认目标 SSH profile 名称、服务器、CloudMeet 实例根目录、Compose project、服务名和期望架构。未命名 profile 时不得猜测；按 SSH 工具的要求先做连接状态测试。

1. 只读预检：确认主机身份、实例路径、当前运行的目标服务镜像/状态、Compose 配置、磁盘空间、服务健康与当前版本；读取部署用 `.env` 时不输出或回显秘密。确认该实例 Compose 中的目标服务名与发布目标一一对应。
2. 在远端确认 Docker 已能通过 digest 拉取已发布镜像，并校验平台架构及镜像身份。若 registry 权限、digest、平台或目标服务映射任何一项不明确，停止，不回退到 `latest` 或未经验证的 tag。
3. 在该实例目录及 Compose project 中只更新目标服务的镜像引用为 `ghcr.io/stevenzxs/cloudmeet-<service>@sha256:<verified-digest>`；保留其余配置和服务不变。部署前记录旧镜像引用作为人工回退依据，不自动回滚。
4. 仅对该服务执行 Compose 拉取/重建（例如 `docker compose pull <service>` 后 `docker compose up -d --no-deps <service>`）。不得运行全栈 `up`、`down`、`prune`，不得删除卷或清理数据。
5. 验证目标容器使用的正是该 digest，检查容器状态、健康检查及该服务相关日志。任何失败即停止后续动作，保留现场；不自动重启其他服务或回滚。
6. 分开报告发布和部署：目标实例、服务、旧/新 digest、Run/Release、执行步骤、健康证据、未完成项及失败证据。未实际验证的 TLS、会议媒体或端到端功能明确标注未验收。

## 必须停止并报告

- 目标不是八个服务之一，或 workflow/material/source SHA、base revision、架构、TLS/origin 契约不一致。
- 基础批次证据缺失、patch 身份推导失败、目标 Release/tag 已存在，或无法确认 tag 不存在。
- artifact、镜像摘要、元数据、发布记录、GHCR digest 或下载内容任何校验失败。
- 用户没有分别授权发布或部署；SSH profile/实例/Compose project/服务映射不明确。
- 目标服务器当前状态与预期不符、镜像无法按 digest 拉取、健康检查失败，或操作会触及其他服务、数据卷或不可逆状态。

停止时说明最后完成的阶段、精确失败项和已保留证据；不扩大修复范围，不触发额外构建/发布，不做破坏性清理。

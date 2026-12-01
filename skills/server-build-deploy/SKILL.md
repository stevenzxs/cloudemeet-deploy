---
name: cloudmeet-server-build-deploy
description: Use when the user requests a standalone CloudMeet server-side container build and GHCR+Release publication, or invokes `@cloudmeet-server-build-deploy --help` to get the complete request template. Triggers on "构建服务端/构建七个服务/构建镜像/发布服务端/服务器打包发布/单独构建服务端". Covers build-server.yml. Not for client builds or deployment.
---

# CloudMeet 七个服务端服务独立构建与发布

本技能只覆盖服务端七个服务的独立构建与发布，使用最小工作流 `.github/workflows/build-server.yml`（version → build → publish 三个 job，结构与 msi/android 技能一致）。它是操作步骤，不构成额外授权；只执行用户明确要求的终点。

## `--help`：完整请求模板

用户输入 `@cloudmeet-server-build-deploy --help` 时，只输出以下模板，不启动构建或发布。请用户一次填写所有适用项；字段已填写完整且彼此一致时，直接按请求执行，不再逐项重复确认。若关键字段缺失、互相冲突或无法通过本技能的验证门槛，只针对具体缺项或冲突提问，或按停止规则报告。

```text
@cloudmeet-server-build-deploy

目标：构建七个服务端镜像
执行终点：仅检查 / 仅构建 / 构建并发布
TLS 模式（expected_tls_mode）：private-ca / public-acme
镜像来源（expected_origin）：填写本次构建要求的 origin 契约值
架构（architecture）：amd64 / arm64
发布授权（publish_images）：false / true

约束或补充说明：无 / 填写
```

填写规则：

- `仅检查`、`仅构建` 必须设置 `publish_images=false`；`构建并发布` 必须由用户明确设置 `publish_images=true`。不从“构建服务端”等模糊措辞推断发布授权。
- 所有字段均已提供且验证通过后，不再询问已回答的问题。运行期间只在出现新的阻断错误、输入不一致或安全门槛未通过时暂停。
- 用户无需填写 `material_commit`。执行时按“构建入口”同步 `main`，读取同步后的完整 HEAD SHA，并将该 SHA 同时作为 `material_commit` 输入；仍须验证它与实际 workflow 提交一致，不一致则停止。
- 此模板只适用于七个服务端镜像构建/发布，不授权目标服务器部署、升级或其他交付终点。

范围：七个 GHCR 容器镜像 `gateway`、`app-web`、`api`、`web`、`prosody`、`jicofo`、`jvb`。**不在范围**：管理后台、H5 资产、目标服务器部署与升级。服务端独立修订策略和分配器由本技能维护。

## 任务终点与授权

- “检查、预检、仅构建”：只读核验或构建（`publish_images=false`），不推 GHCR、不建 Release。
- “构建并发布”：用户明确授权本批发布时才设 `publish_images=true`；推送镜像到 GHCR 并创建 Release。发布不包含任何目标服务器操作。
- 本技能没有部署终点。安装、TLS、会议媒体验收不在范围，证据统一标注 `NOT_DEPLOYED`。

## 版本规则

- 修订号 `rN` 由服务端专属分配器 `.github/workflows/allocate-server-revision.yml` 写入 `skills/server-build-deploy/config/version-policy.json`；计数从 r63 起步，首次分配为 r64。失败或取消同样消耗编号，不回收编号。
- 服务端版本：`server_version = 11248.0.1+rN`，`server_tag = 11248.0.1-rN`；镜像 tag 与 Release tag 为 `<server_tag>-<run_id>-<attempt>`。

## 固定契约（不得在本任务中更换）

- 源码：`sources.json` 的七个服务及 lifecycle（docker-jitsi-meet rootfs），与 workflow 检出 commit 三方一致（构建前断言 checkout == sources.json）。
- `version-policy.json` 中既有 `last_allocation` 是不可改写的分配审计记录；其中旧服务 pin 仅用于复核历史请求。当前构建清单只认 `sources.json` 与 workflow 七服务矩阵。
- 镜像命名：`ghcr.io/stevenzxs/cloudmeet-<service>:<server_tag>-<run_id>-<attempt>`；发布记录以 digest 固定引用（`images.json`）。
- Release 命名：`cloudmeet-<server_tag>-<run_id>-<attempt>`，与既有联合 Release 序列同规。
- 基础镜像按 Dockerfile 内 digest 固定引用；构建器镜像（node/golang/temurin）为构建环境，不进入交付身份。

## 构建入口（GitHub Actions `build-server.yml`）

1. **统一使用 `main` 分支**：确认配置仓库 GitHub 默认分支为 `main`，且本地工作区干净；执行 `git fetch origin main`，切换到本地 `main`（若不存在则从 `origin/main` 建立），再以 `git merge --ff-only origin/main` 同步。若当前分支不是 `main`，不得在存在未提交改动时切换；若无法快进或远端默认分支不是 `main`，停止并报告，不得改用旧分支或强制覆盖。同步后自动读取 `git rev-parse HEAD` 的完整 SHA 作为 `material_commit`，传给 workflow；该值必须等于 workflow 实际提交。
2. `workflow_dispatch` 输入：`expected_tls_mode`（默认 `private-ca`）、`expected_origin`、`material_commit`、`architecture`（默认 `amd64`）、`publish_images`。
3. `version` job：调用服务端专属分配器，输出 assignment 与 origin 契约。
4. `build` job（按架构原生 runner，七服务矩阵）：检出 deploy@material_commit 与对应源码@固定 commit → `tools/build-service.sh <service>` 完成七镜像构建 → `docker save` tar.gz + `build-evidence.json` → artifact 保留 14 天。
5. `publish` job（仅授权）：下载同一 Run/attempt 全部 artifact → 逐服务校验 tar.gz 摘要 == 证据 → `docker load` → tag/push GHCR → 记录 digest 生成 `images.json` → 组 Release 安装包（`images.json`、七份 `<service>-build-evidence.json`、`compose.yaml`、`default.env.example`、两种 Caddyfile、`INSTALL.md`）→ 显式检查每个必需资产非空 → 将隐藏源模板 `.env.example` 以普通文件名 `default.env.example` 放入 Release → 使用 `find` 枚举所有普通文件生成 `SHA256SUMS` 并在发布前执行 `sha256sum --check` → 组成显式上传列表 → `gh release create --draft`（**不带资产**）→ `gh release upload` 同步上传（退出码即权威校验）→ `gh release edit --draft=false` 公开。

## Release 资产（v1 最小集）

- `images.json`：七服务 GHCR digest 固定引用、批次、Run/attempt、部署提交，状态 `PUBLISHED_NOT_DEPLOYED`。
- `compose.yaml`、`default.env.example`、TLS 模式对应的 `Caddyfile.public-acme` / `Caddyfile.private-ca` 与 `INSTALL.md`：逐项断言存在并非空，使用最终发布文件名纳入 `SHA256SUMS`；安装时由 `default.env.example` 复制生成 `.env`。
- `api` 使用专用 PostgreSQL 数据库 `jitsi_meet` 与独立持久卷 `api-postgres-data`；不得配置 SQLite。API 等待该 PostgreSQL 健康后启动，凭据由 `API_POSTGRES_PASSWORD` 提供。
- `<service>-build-evidence.json` × 7：各服务构建证据（源码 commit、镜像 ID/产物摘要、架构）。
- `SHA256SUMS`：上述全部资产摘要。

本 Release 附带首次安装所需静态材料；安装、TLS 和会议媒体验收仍由部署侧授权并执行，本技能不操作目标服务器。

## 已知陷阱（与 MSI 链路共享的实测教训）

- **publish job 不 checkout 仓库**：`gh release *` 需要 `GH_REPO` 环境变量（r55 失败点）。
- **GitHub 资产列表可见性延迟 2–6+ 分钟**：禁止资产计数轮询；`gh release upload` 同步退出码才是权威判据（r56–r58 失败点，r59 实证修复）。
- **失败即消耗 rN，不回收**：修复材料后必须新 Run/新编号。
- **bash 单引号不展开变量**：`'$GITHUB_SHA'` 是字面字符串，材料一致性断言恒失败（r61 失败点）；shell 变量引用必须双引号（测试已钉住）。
- **`fromJSON` 只解析 JSON**：commit SHA 以数字开头时 `fromJSON('2768…')` 按数字解析报模板无效（r62 失败点）；固定 ref 直接写字面量，测试钉住与 sources.json 一致。
- **Maven Central 限流 CI（429）**：`api`/`jicofo`/`jvb` 构建必须经腾讯云镜像路由（settings.xml mirrorOf=central），直连 Central 会被 429 拖死（r62 api 失败点）。

## 必须停止并报告的情形

- material_commit 与 workflow/检出提交不一致；源码 checkout 与 `sources.json` pin 不一致。
- 构建任一步骤失败（编译、lua 依赖摘要、Dockerfile 构建、镜像架构不符）。
- 发布前 tar.gz 摘要与证据不符；GHCR push 失败；Release 上传失败。
- 请求超出“构建+发布”终点（部署、升级、H5、安装包组装、证书切换）。

停止时说明已完成的最后阶段、精确失败项、保全的证据位置和仍未执行的阶段；不自行扩大修复范围。

---
name: cloudmeet-single-build-deploy
description: Use when building, publishing, or deploying a patch for one CloudMeet server service. Triggers on single-service hotfixes, patch releases, and requests to update one service on a server. Uses the existing build-single workflow; publish and deployment authorization are separate.
---

# CloudMeet 单服务构建、发布与更新

适用于七个服务：`gateway`、`app-web`、`api`、`web`、`prosody`、`jicofo`、`jvb`。按 `sources.json` 和 workflow 使用的规范服务名选择目标。

## `--help` 请求模板

用户输入 `@cloudmeet-single-build-deploy --help` 时，不启动构建、发布、SSH 或部署。直接给出以下可复制模板，并说明用户应一次填完本次操作涉及的字段。没有发布或部署需求的字段可明确填“不需要”；不得用默认值代填缺失的授权或服务器信息。

```text
@cloudmeet-single-build-deploy
操作：构建 / 构建并发布 / 构建、发布并部署（选一）
目标服务：gateway | app-web | api | web | prosody | jicofo | jvb
基础联合版本 base_revision：<已发布的 rN 数字，不带 r>
TLS 模式：private-ca | caddy-public-acme
访问源站 origin：<DNS 名称或 IP，含 http:// 或 https://>
部署配置提交 material_commit：<完整 40 位 Git SHA>
目标架构 architecture：amd64 | arm64

发布授权：仅构建 / 我明确授权发布 patch 镜像及 Release（选一）
部署授权：不部署 / 我明确授权部署到下列目标（选一）
SSH profile：<已配置的 profile 名；不部署填“不需要”>
实例目录：<服务器上的 CloudMeet 实例目录；不部署填“不需要”>
Compose project：<项目名；不部署填“不需要”>
Compose service：<对应的单个 Compose 服务名；不部署填“不需要”>
```

示范提示词（值需按本次目标替换，不要照抄示例 SHA 或主机信息）：

```text
@cloudmeet-single-build-deploy
操作：构建并发布
目标服务：api
基础联合版本 base_revision：45
TLS 模式：caddy-public-acme
访问源站 origin：https://meet.example.com
部署配置提交 material_commit：<完整 40 位 SHA>
目标架构 architecture：amd64
发布授权：我明确授权发布 patch 镜像及 Release
部署授权：不部署
SSH profile：不需要
实例目录：不需要
Compose project：不需要
Compose service：不需要
```

先从 `sources.json` 与本地 Git 证据校验目标服务及 `material_commit`；不要要求用户重复提供可从受信本地文件直接确认的锁定源码 pin。若必填项缺失或彼此冲突，只发出**一条合并后的澄清消息**，列齐所有阻塞项，不逐项反复确认。对发布和部署仍需分别取得模板中明确的授权；缺少授权就停止在相应阶段，不把“操作：构建并发布”或“构建、发布并部署”单独当作授权。

## 流程

1. 从 `sources.json` 取得目标服务已锁定的源码提交，不自行改 pin。确认 `material_commit` 与 workflow 要求一致。
2. 使用 `.github/workflows/build-single.yml`，填写 `base_revision`、`target`、`expected_tls_mode`、`expected_origin`、`material_commit` 和 `architecture`。patch 编号由 workflow 自动分配。
3. 仅构建时 `publish_images=false`；用户明确要求发布后才置为 `true`。发布后核实 run、目标、源码提交、Release 和镜像 digest。
4. 用户明确要求部署后，连接指定 SSH profile。只确认主机、Compose project、target service 和 architecture。
5. 用已验证的镜像 digest 更新 target service，只重建该 Compose 服务，不运行全栈更新。
6. 检查目标服务状态和 health check，分别报告构建/发布与部署结果。

## 停止条件

- 目标无法映射到上述服务，源码 pin 或 workflow 输入不符合要求。
- 发布未获明确授权、发布证据/digest 校验失败，或部署未获单独授权。
- 指定主机、实例或 Compose 目标服务无法确认，或目标服务更新/健康检查失败。

只处理本次目标服务的构建、发布和更新。

---
name: cloudmeet-single-build-deploy
description: Use when building, publishing, or deploying a patch for one CloudMeet server service. Triggers on single-service hotfixes, patch releases, and requests to update one service on a server. Treat an explicit request to build/publish/deploy as authorization for those named actions; use the target source repository's current GitHub main as the source of truth.
---

# CloudMeet 单服务构建、发布与更新

适用于七个服务：`gateway`、`app-web`、`api`、`web`、`prosody`、`jicofo`、`jvb`。按 `sources.json` 和 workflow 使用的规范服务名选择目标。

## `--help` 请求模板

用户输入 `@cloudmeet-single-build-deploy --help` 时，不启动构建、发布、SSH 或部署。直接给出以下可复制模板，并说明用户应一次填完本次操作涉及的字段。没有发布或部署需求的字段可明确填“不需要”。

```text
@cloudmeet-single-build-deploy
操作：构建 / 构建并发布 / 构建并发布并部署（选一）
目标服务：gateway | app-web | api | web | prosody | jicofo | jvb
基础联合版本 base_revision：<已发布的 rN 数字，不带 r>
TLS 模式：private-ca | caddy-public-acme
访问源站 origin：<DNS 名称或 IP，含 http:// 或 https://>
目标架构 architecture：amd64 | arm64

部署目标（仅部署时填写）：<SSH profile、实例目录、Compose project、Compose service>
```

示范提示词（值需按本次目标替换，不要照抄示例主机信息）：

```text
@cloudmeet-single-build-deploy
操作：构建并发布
目标服务：api
基础联合版本 base_revision：45
TLS 模式：caddy-public-acme
访问源站 origin：https://meet.example.com
目标架构 architecture：amd64
```

先确认目标服务映射和 GitHub 源仓库；不得要求用户提供部署仓库 SHA、源码 pin 或重复授权。操作字段中明确写出“构建并发布”即授权发布；明确写出“部署”并指定服务器即授权部署。只有确实缺少 workflow 必填项或部署目标无法从服务器只读配置确认时，才发出**一条合并后的澄清消息**。

## 流程

1. 从目标服务对应的 GitHub 仓库获取 `main` 当前 SHA，并将其作为本次目标源码版本。不得要求用户与本地 checkout 比较，也不得为使用远端 main 追问是否更新 `sources.json`。
2. 使用 `.github/workflows/build-single.yml`，填写 `base_revision`、`target`、`expected_tls_mode`、`expected_origin` 和 `architecture`。部署配置 SHA 自动绑定本次 workflow 的 `GITHUB_SHA`；patch 编号由 workflow 自动分配。
3. 用户说“构建并发布”时设置 `publish_images=true`；只说“构建”时保持 `false`。发布后核实 run、目标、源码提交、Release 和镜像 digest。
4. 用户明确要求部署到某服务器时，即视为部署授权；连接匹配的 SSH profile，并从服务器配置核实实例目录、Compose project 和 target service，不重复询问已可验证的信息。
5. 用已验证的镜像 digest 更新 target service，只重建该 Compose 服务，不运行全栈更新。
6. 检查目标服务状态和 health check，分别报告构建/发布与部署结果。

## 停止条件

- 目标无法映射到上述服务、GitHub main 无法解析，或 workflow 与远端 main 源码策略不兼容。
- 发布证据/digest 校验失败。
- 指定主机、实例或 Compose 目标服务无法确认，或目标服务更新/健康检查失败。

只处理本次目标服务的构建、发布和更新。

## 缺失信息处理

先从 GitHub、当前 release 和指定服务器的只读配置获取可核实信息。只有仍缺少 workflow 必填项或目标存在歧义时，才向用户提问；把所有阻塞项合并到一条消息中。用户已明确要求的构建、发布、部署动作不再二次确认。

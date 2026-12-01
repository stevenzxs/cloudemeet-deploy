---
name: cloudmeet-single-build-deploy
description: Use when building, publishing, or deploying a patch for one CloudMeet server service. Triggers on single-service hotfixes, patch releases, and requests to update one service on a server. Uses the existing build-single workflow; publish and deployment authorization are separate.
---

# CloudMeet 单服务构建、发布与更新

适用于八个服务：`gateway`、`app-web`、`api`、`jitsi-mgr`、`web`、`prosody`、`jicofo`、`jvb`。按 `sources.json` 和 workflow 使用的规范服务名选择目标。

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

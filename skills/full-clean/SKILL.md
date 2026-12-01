---
name: cloudmeet-full-clean
description: Use when completely wiping a running CloudMeet instance from a Linux server (all service containers, compose volumes, cloudmeet images, instance data, secrets and certificates) to prepare for a clean reinstall. Triggers on "完整清除实例/清除云会议实例/卸载 CloudMeet/清理服务器实例/full clean/删除实例重装". Every run requires explicit host, instance root and read-only inventory confirmation before any deletion. Not for backup, reinstall, upgrades, or build/release.
---

# Skill: full-clean

# CloudMeet 实例完整清除（为重装做准备）

本技能用于把指定服务器上正在运行的 CloudMeet 实例**彻底清除**：全部服务容器、项目卷、镜像、实例数据、秘密与证书。它是操作步骤，不构成额外授权；每次清除都必须由用户明确给出主机与实例路径并确认盘点清单。清除不等于重装，重装是另一个独立动作。

设计依据：`docs/superpowers/specs/2026-11-27-full-clean-design.md`。

## 范围

- **清除**：compose project 全部容器（包括项目内 PostgreSQL）；带 `com.docker.compose.project` 标签的卷（包括 PostgreSQL 数据卷、caddy_data/caddy_config）；CloudMeet 镜像（包括 `cloudmeet/*` 和 `ghcr.io/<owner>/cloudmeet-*` 仓库中的无 tag 镜像）；实例根目录整体（含 `.env` 秘密、`data/`、`host-control` CA 与 gateway 证书）。删除项目 PostgreSQL 容器及数据卷不需要连接数据库或执行 SQL。
- **外置 PostgreSQL**：只有 jitsi-mgr 明确配置为独立的 PostgreSQL 服务时，才额外清理其专用 schema；必须确认 JDBC URL 为 postgres 且库名含 `jitsi`，使用实例凭据。配置缺失或无法识别时，不要猜测或连接；报告为未识别的外置目标。Compose 内 PostgreSQL 的数据清理由项目卷处理。
- **保留**：包外 target.env（重装复用）、Docker Engine、一切非 CloudMeet 资源。
- **不做**：备份（用户明确选择不备份）、全局 prune、客户端 CA 信任处理、重装或其验证。

## 执行（两阶段，缺一不可）

工具：`skills/full-clean/tools/clean.py`（自包含；需 Python 3）。**默认本地模式**：把脚本上传到目标服务器后在该服务器直接运行，无 SSH 客户端、主机指纹与密钥环节；`--remote` 为旧 SSH 远程模式（需 `--host`/`--identity-file`/`--accept-fingerprint`）。

1. **只读盘点**（必做第一步）：

   ```bash
   # 在目标服务器上执行
   python3 -B clean.py --instance-root /绝对/路径/实例根
   ```

   输出 JSON 清单：主机、compose project、容器（单独标出 postgres 容器）、卷（单独标出 postgres 数据卷）、镜像及可识别的外置 postgres 目标库。`postgres: null` 仅表示未发现外置 schema 清理目标，不表示项目内 postgres 容器或数据卷未被盘点；清除它们依靠 project 容器和卷。实例标记同时兼容旧格式（candidate.json/jitsi-base.yaml）与新格式（compose.yaml/images.json，server-build-deploy 安装的实例）。

2. **人工核对清单**：确认清单里的每一项都属于要清的实例；出现陌生容器/卷/镜像或多实例迹象时停止。

3. **执行清除**：同一命令加 `--apply`。按清单顺序执行（容器→卷→网络→镜像→实例根；如存在已识别的外置 postgres 目标，再处理其 schema），结束后自动验证零残留并输出 `READY_FOR_REINSTALL`。

### 中断后只删除剩余实例目录

如果此前完整清除已完成容器、项目卷和 CloudMeet 镜像的删除，但实例根目录未删除或删除前进程中断，可使用目录专用模式完成最后一步。该模式只作用于 `--instance-root` 指定的路径，不检查实例标记或 `data/` 是否存在，也不触碰 Docker 资源；仍保留危险路径校验。远程模式仍要求 host key 指纹核验。

```bash
# 先检查命令参数和目标路径；不执行删除
python3 -B clean.py --instance-root /opt/cloudmeet --remove-instance-root-only

# 明确执行精确的 rm -rf -- /opt/cloudmeet，并验证路径已不存在
python3 -B clean.py --instance-root /opt/cloudmeet --remove-instance-root-only --apply
```

此模式只适用于已完成资源清理后的中断收尾，不替代常规只读盘点和清单确认；`--apply` 必须明确提供。

## 必须停止并报告的情形

- `--remote` 模式下 SSH 不通、指纹缺失或不匹配。
- 实例标记缺失（candidate.json/jitsi-base.yaml/compose.yaml/images.json 与 data 不可同时验证）、多 CloudMeet compose project 并存、实例根为危险路径。
- 确认存在外置数据库时，jitsi-mgr URL 为未知形态、库名不含 `jitsi`（疑似共享库）或目标上 `psql` 不可用。该停止条件不适用于已盘点的 Compose PostgreSQL 容器及其卷。
- 清除后验证发现任何残留。
- 请求超出清除范围（安装、备份、客户端操作、其它实例）。

停止时报告：已完成的阶段、精确失败项、远端当前状态、仍未执行的阶段；不自行扩大清除范围。

## 清理后的重装注意事项

- CA 与 JWKS 密钥已清除：重装后生成全新 CA，客户端必须重新分发/信任新 CA 根，旧信任记录无效。
- `.env` 秘密已清除：重装会生成全新秘密，旧 token/会话全部失效。
- ACME 缓存（caddy_data）已清除：首次重装会重新向公共 CA 申请证书，受速率限制影响需留意。

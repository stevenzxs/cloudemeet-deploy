# 补丁说明（已迁移）

2026-11-29：全部运行时补丁已固化为源码修改，随自建镜像构建，本目录不再作为部署覆盖层使用。

| 原补丁 | 新位置（维护源） | 固化提交 |
|---|---|---|
| web/custom-interface_config.js（品牌、关水印/推广） | `jitsi-meet` 源码 `interface_config.js` | `e41715812`（release-11248） |
| web/custom.css、custom-head.html、nginx-custom/custom-css.conf | `jitsi-meet` 源码 `css/custom.css` + `head.html`（直接 `<link>`，不再需要 nginx 别名/SSI） | `e41715812` |
| web/host-control-custom-config.js（主持人转移菜单按钮） | `jitsi-meet` 源码 `config.js` 尾部（保持 `cloudmeetHostTransferEnabled` 门控，默认不启用） | `e41715812` |
| prosody/mod_muc_jwt_owner.lua（JWT 主持人角色） | `jitsi-meet-prosody` 源码 `jitsi-plugins/cloudmeet/`，MUC 组件无条件启用 | `c1affe0`（main） |
| prosody/mod_muc_host_transfer.lua | 早已在 `jitsi-plugins/cloudmeet/`（已验证与补丁副本逐字节一致）；功能默认关闭，启用流程见下 | — |

保留内容：

- `prosody/HOST-TRANSFER.md`：主持人转移（可选能力）的协议与操作手册，默认不自动开启。
- `optional-http/`：HTTP external API 补丁归档，HTTPS 基线不挂载，仅存档。

`config/start.sh` 不再复制补丁文件；品牌/插件是否生效以构建镜像内容为准，部署侧无需覆盖。变更上述行为须改对应源码仓并推进 `sources.json` pin。

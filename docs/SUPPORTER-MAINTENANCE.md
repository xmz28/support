# 赞赏名单维护

这份名单由作者的多个项目共用。公开数据以 [supporters.json](../supporters.json) 为准，README 的彩色图片和可搜索文字名单由脚本生成。适配、代码及测试贡献名单另行维护。

## 更新流程

1. 先查看开发项目私有 `.local/SupportLedger/status.json`，确认上次截图覆盖截止时间。新截图从此时间之后开始，可附一条旧记录方便去重。
2. 微信、支付宝分开对账，核对每天的笔数、合计和新增差额。列表截图与付款详情不能重复登记；相同脱敏姓名不能直接合并。指定昵称优先，已确认同一人的多笔赞赏才累计。
3. 在私有账本完成金额累计和公开候选名单，保留旧编号。公开 JSON 的名单条目只包含 `id`、`name`、`color`。可选的顶层 `ember_supporter_ids` 保存火红样式对应的金色条目 ID。旧版 App 使用原有金色，网站与新版 App 读取火红样式。金额、订单号、逐笔付款时间及截图单独保存在私有账本。
4. 更新 `revision`、整理日期和截图覆盖截止时间。修订号必须递增；截图截止与整理、打包或上传时间不同。渠道截止不同时，统一截止保守取较早值。
5. 在仓库目录执行：

   ```sh
   python3 scripts/render_supporters.py
   python3 /path/to/codex-playbook/skills/xmz-supporter-list/scripts/validate_supporters.py --repo .
   ```

6. 同步指定 App 的内置 JSON，再检查本地版本与云端候选名单一致。名单更新本身不要求修改 App 版本或发布安装包。
7. 仅提交公开结果。上传后回读 GitHub 文件核对，更新私有状态和下次截图起点。

## 避免名单图片缓存

README 中的两种语言名单图片都必须使用 `assets/supporters-zh.svg?v=<revision>` 或对应英文链接。只改 SVG 内容但保持同一图片地址，可能出现标题已是新人数、图片仍是旧名单的情况。

每次生成后检查图片内各组数量、指定昵称与 JSON 一致；文字名单也必须可搜索。不要仅凭页面标题判断更新成功。

## 本地辅助校验

验证器只读取输入，不修改或上传文件。可额外核对 App 内置名单及私有状态：

```sh
python3 /path/to/codex-playbook/skills/xmz-supporter-list/scripts/validate_supporters.py \
  --repo /path/to/support \
  --app-json /path/to/project/App/Support/supporters.json \
  --status /path/to/project/.local/SupportLedger/status.json
```

它会检查 JSON 字段、唯一编号、截止格式、生成文件是否过期、图片修订号，以及可选的本地同步状态。截图去重、身份确认和指定昵称仍需对账确认，脚本不能自动推断付款者身份。

## Codex 专用技能

[技能说明](https://github.com/xmz28/codex-playbook/blob/main/skills/xmz-supporter-list/SKILL.md)在 codex-playbook 统一维护，可将 codex-playbook 中的 `skills/xmz-supporter-list` 文件夹安装到本机 Codex 的技能目录。之后可直接说“用 xmz-supporter-list 更新赞赏名单”，并提供新增截图。

这个公开仓库不保存私有账本；换电脑时需要另外、安全地迁移原有账本。只有公开 JSON 时，不能恢复历史金额或猜测累计关系。

名单更新时同步 CarWithin 的 `App/Support/supporters.json`。后续打包只验证该文件正确进入最终安装包，不重复对账，也不强制再次从 GitHub 下载。

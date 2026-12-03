# 赞赏名单维护约定

- 用户要求更新赞赏名单时，先读取并遵循 [xmz-supporter-list](https://github.com/xmz28/codex-playbook/blob/main/skills/xmz-supporter-list/SKILL.md)。流程说明见 [维护说明](docs/SUPPORTER-MAINTENANCE.md)。
- `.local/SupportLedger/` 属于开发项目的私有数据，不上传截图、金额、订单号或交易映射。没有私有账本不能反推历史累计。
- `supporters.json` 为公开名单源。修改后运行生成器和验证器，同步三份 README、中英文 SVG 与已指定 App 内置 JSON。
- 名单图片链接必须带当前 `revision` 参数，避免新标题配旧缓存图。
- 开始与完成时明确说明截图覆盖截止时间（北京时间），各渠道不同时分别记录；不能用提交或打包时间代替。
- 保留中英文切换、作者内容、二维码及有效入口。提交说明用中文，按用户授权范围上传，上传后回读核对。

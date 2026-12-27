# 空空 · Clash / Stash 共用规则
先行测试版。只发布公开域名规则及生成器，不含私人节点、订阅、密码、客户端完整配置。现网不自动切换。

- `rules/kk-ai.list`：自维护 AI 精确域名（含 Gemini Notebook 新旧入口及 API）。
- `rules/kk-google-auth.list`：保留原 Google 登录分流位置。
- `rules/v2fly-ai.list`：V2Fly Google DeepMind、OpenAI、Anthropic 源文件自动转换，明确排除带广告/遥测属性及正则的条目。MIT 许可证与原文件见 `upstream/v2fly/`。
- `rules/sukka-domestic.list`：Sukka 国内服务域名，AGPL-3.0；完整上游生成文本、许可和来源链接见 `upstream/sukka/`、`upstream/manifest.json`。上游构建源码：https://github.com/SukkaW/Surge 。原作者及其权利归属保持不变。

GitHub Actions 每六小时同步；任意源下载、格式、关键域名或最小行数校验失败，就停止，不推送，保留最后一次成功版本。哈希记录在 manifest，便于回溯。定时任务可能延迟。客户端每六小时后台更新规则集，不需要为了增删域名重启服务。更改规则组或顺序仍需要发布配置。

本地生成器接收两份用户自己的 Clash/Stash 成品，验证原有规则完全相同；只替换 AI/Google 登录的内联块为共同规则集，增加 V2Fly AI 并保留原 AI 规则，增加 Sukka 国内域名直连在国外网站兜底前。原节点、DNS、策略组、其余规则和已有远程资源引用保持不变。完整测试配置仅保存到仓库之外的受限目录；请勿提交。运行需要 PyYAML。

```
python3 scripts/sync.py
python3 -m unittest discover -s tests -v
python3 scripts/build_profiles.py --clash /outside/clash.yaml --stash /outside/stash.yaml --out /outside/private-test
```

参考：[Stash 规则集文档](https://stash.wiki/rules/rule-set) · [Mihomo 规则集](https://wiki.metacubex.one/config/rule-providers/) · [V2Fly](https://github.com/v2fly/domain-list-community) · [Sukka](https://github.com/SukkaW/Surge)

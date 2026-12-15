# 客户端安装与调用

以下说明依据官方文档整理，适用于本地会话。选择用户级或项目级目录，把完整的 `adaptive-workflow` 文件夹放进去。文件夹内应直接包含 [SKILL.md](../skills/adaptive-workflow/SKILL.md)、`scripts/` 和 `references/`。`~` 表示用户主目录，项目路径从项目根目录算起。

## 安装与调用

| 工具 | 用户级目录 | 项目级目录 | 如何检查安装 |
| --- | --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/` | `.agents/skills/` | 在技能列表中查找 `adaptive-workflow`，或输入 `$adaptive-workflow` |
| [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.md) | `~/.dsh/skills/` | `.dsh/skills/` | 在启用了 [skill 工具](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/tool-skill/README.md)的会话中输入 `/adaptive-workflow` |
| [Antigravity IDE](https://antigravity.google/docs/skills/?tab=ide) | `~/.gemini/config/skills/` | `.agents/skills/` | 打开代理侧栏的 Customizations |
| [Antigravity CLI（agy）](https://antigravity.google/docs/skills/?tab=cli) | `~/.gemini/config/skills/` | `.agents/skills/` | 输入 `/skills`，会话中更新后可用 `/skills reload` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `.claude/skills/` | 在本地终端会话中输入 `/skills` |

DeepSeek Harness 也会扫描项目和用户级的 `.agents/skills/`。使用自定义 `DSH_HOME` 时，用户级目录位于该目录下的 `skills/`。目录下应直接包含 `adaptive-workflow/SKILL.md`。如果自定义配置关闭了默认技能目录，请先核对[文件系统技能提供程序的设置](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.md)。

同时使用 Antigravity IDE 和 `agy` 时，按表中路径安装一次即可。根据 [Google 的技能目录说明](https://antigravity.google/docs/skills/)，IDE 也兼容旧目录 `~/.gemini/antigravity/skills/`。`agy` 还会读取 `~/.agents/skills/`、`~/.gemini/antigravity-cli/skills/` 和 `~/.gemini/skills/`。排查同名旧版本时，可在 [CLI 的技能列表](https://antigravity.google/docs/customization-discovery/?tab=cli) 中查看实际路径。

[Antigravity](https://antigravity.google/docs/skills/#how-the-agent-uses-skills) 和 [Claude Code](https://code.claude.com/docs/en/skills#create-your-first-skill) 都会根据任务和技能描述判断是否加载。需要明确调用时，可以说“请用 adaptive-workflow 核对两个窗口同时保存报价单时的行为”。也可以在 [Antigravity 的斜杠菜单](https://antigravity.google/docs/slash-commands/#custom-and-plugin-skill-commands) 或 [Claude Code 的输入框](https://code.claude.com/docs/en/skills#create-your-first-skill) 中输入 `/adaptive-workflow`，后接任务说明。

## 可选的常驻规则

希望代理在复杂任务、验证失败或收到纠正时主动考虑这个技能，可以把[示例规则](../examples/AGENTS.md)追加到对应范围的一个文件中，保留原有内容。

| 工具 | 用户级规则 | 项目级规则 |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/guides/agents-md/) | `~/.codex/AGENTS.md` | `AGENTS.md` |
| [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.md) | `~/.dsh/AGENTS.md` | `AGENTS.md` |
| [Antigravity IDE](https://antigravity.google/docs/rules/?tab=ide) 和 [agy](https://antigravity.google/docs/rules/?tab=cli) | `~/.gemini/GEMINI.md` 或 `~/.gemini/AGENTS.md` | `GEMINI.md` 或 `AGENTS.md` |
| [Claude Code](https://code.claude.com/docs/en/memory) | `~/.claude/CLAUDE.md` | `CLAUDE.md` 或 `.claude/CLAUDE.md` |

如果项目已有 `AGENTS.md`，可在同目录的 `CLAUDE.md` 中单独写一行 `@AGENTS.md`，[共用一份规则](https://code.claude.com/docs/en/memory#share-one-file-with-other-coding-tools)。Claude Code 从 2.1.277 起支持直接读取 `AGENTS.md`。默认设置下，工作目录或上级目录中已有项目级 `CLAUDE.md`、`.claude/CLAUDE.md` 或 `CLAUDE.local.md` 时，需显式导入或调整[项目指令设置](https://code.claude.com/docs/en/memory#when-claude-code-reads-agents-md)。

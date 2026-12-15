# Adaptive Workflow

Adaptive Workflow 是一个适用于 Codex、Claude Code、Google Antigravity 和 DeepSeek Harness 的 Skill。遇到不确定的地方，助手先查资料或做个小实验。几种方案都可行、选择又会影响结果时，它会说明取舍，提出建议，请你决定。经过验证的通用方法可以保存在本机，供后续对话查阅。

## 缘起

这个项目起源于 xQc 和两位 AI 从业者 Lauren（Poteto）、Thariq 的一次直播对谈。当时 xQc 正在用虚幻引擎 5 做一款恐怖游戏。他花了不少时间调整教室的画面，谈到玩家在教室里究竟要做什么，玩法还没想清楚。

Lauren 建议先把最有意思的那一小段做出来，亲手试几轮。xQc 说，他需要先看到一个满意的房间，才容易想象接下来的情节。Thariq 提了个折中的办法，让模型在后台继续做场景，同时做一个很粗的小游戏试手感。

这段讨论后来写进了 Skill。做原型之前，先弄清楚要验证什么。想看房间有没有压迫感，一张画面就可能够用。想知道逃脱过程好不好玩，就得有一段能上手试的玩法。

仓库把对谈中有关参考资料、快速原型、任务分工和反馈的建议整理成了 [工作规则](skills/adaptive-workflow/SKILL.md)。经验库、版本检查和下面的测试用例是后续独立实现的部分。项目由个人维护，与对谈参与者及其所在机构无隶属关系。

## 工程任务

这个技能主要在三类任务中使用。具体检查项见[工程检查](skills/adaptive-workflow/references/engineering.md)。

| 任务 | 要验证的问题 | 可以怎样检查 |
| --- | --- | --- |
| 3D 建模 | 导出的几何是否符合用途 | 回读一条已知长度，核对坐标、孔位和封闭性。运动件另查中间姿态 |
| 代码开发 | 改动是否真的修复了故障 | 用同一输入复现和复测，再检查相邻行为及重复执行 |
| 模拟仿真 | 结果是否足以支持结论 | 对照解析解、守恒或独立基准，检查网格和时间步变化对目标量的影响 |

例如，管长和内径相同，压降随流速变化的规律仍取决于流态。只有这两个尺寸时，助手应先问流量或平均流速，再选择适用的计算方法。

## 缺少参考资料时

如果只说“我想建模”，助手需要先弄清你想做什么。知道对象以后，下一步取决于模型的用途。

| 需求 | 助手会怎么做 |
| --- | --- |
| 照着家里的台灯做一个模型 | 先看已有照片。如果照片看不到转轴，就请你补一张侧面照。需要等比例还原时，再确认一个实测尺寸 |
| 按公开型号还原产品 | 查找厂商图纸、规格和实物照片，核对型号与视角，列出用到的来源 |
| 设计一盏原创阅读灯，没有参考图 | 有生图或建模工具时，先做概念图或草模，比较灯臂结构、收纳方式和外形 |

查找、查看和生成图片需要客户端提供相应工具。Skill 本身不附带搜索引擎或生图模型。生成图可以用来选外形，涉及加工的尺寸仍需查图纸或实测。更多例子见[参考资料与工具选择](skills/adaptive-workflow/references/resources.md)。

## 设计方向还没想清楚时

“想让这个书架看起来轻一点”，可能是想把板材做薄，也可能是想透过书架看到后面的墙。前一种改厚度，后一种改背板。谈方案时，助手可以先把这两种效果描述清楚。手边有喜欢的照片，指出其中一处就够了。

如果已经决定保留厚边框，就在相同角度下比较背板的开口。做网页也一样。想让一段文字读起来轻松一些，可以先用同一段文字对比两种行距，再放到实际手机宽度下看会不会挤掉下一段的标题。

仓库里有一组[多轮检查](tests/visual-feedback.md)，可以用来观察助手有没有用上反馈，改过以后还保留了哪些要求。

## 交付前怎样检查

项目已有测试或预览入口时，优先使用项目自己的工具。交付网页时看实际使用宽度下的文字、按钮和图注。交付三维模型时量最终尺寸，同时检查原来要求保持不变的部分。具体做法分成[前端](skills/adaptive-workflow/references/frontend.md)、[建模](skills/adaptive-workflow/references/modeling.md)和[工程检查](skills/adaptive-workflow/references/engineering.md)三份说明。

单文件 HTML 草稿可以用附带的脚本测量。例如标题用了 `h1`，图注用了 `.caption`，从仓库根目录运行以下命令。

```sh
python -I -X utf8 skills/adaptive-workflow/scripts/layout.py index.html 360 720 --select "h1,.caption"
```

脚本使用本机的 Chrome、Chromium 或 Edge，需要 Python 3.9 及以上。每个选择器都应命中元素。结果中会列出元素位置和可能的重叠、越界。需要保存预览时加上 `--screenshot preview.png`，已有文件不会被覆盖。

该工具只适用于可信的本地静态样页。测量时页面脚本和外部资源不加载。它无法判断设计是否合适，也不能代替实际操作。依赖外部样式或脚本的页面请用项目原有方式打开。

## 什么时候需要用户决定

假设你要做一个本地报价工具，两个窗口可以同时编辑同一张报价单。销售希望最后一次保存生效，财务担心价格被覆盖。

助手可以先把分歧说具体。

> 两个窗口打开时都是 100 元。甲先存了 110 元，乙随后存了 120 元。原单上应该保留哪个价格？我建议保留 110 元，把 120 元另存为副本，并提示乙核对。

确定规则后，测试也就有了明确的预期。两个进程都读到原来的 100 元，再分别保存。关掉程序重新打开，检查原单和副本的价格，并确认修改副本不会影响原单。

保留哪一份报价由这个项目决定。让两个进程从同一版本开始写入，再重新打开文件核对结果，这个测试方法可以用在其他项目里。

## 安装

从 [Releases](https://github.com/Aktinos/adaptive-workflow/releases/latest) 下载 `adaptive-workflow.zip`，解压后把整个 `adaptive-workflow` 文件夹放进下表中的一个目录。四个客户端使用同一个压缩包。运行本地经验库需要 Python 3.9 或更高版本，无需安装第三方包。

| 客户端 | 用户级技能目录 | 项目级技能目录 | 手动调用 |
| --- | --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/` | `.agents/skills/` | `$adaptive-workflow` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `.claude/skills/` | `/adaptive-workflow` |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `~/.gemini/config/skills/` | `.agents/skills/` | 在任务中点名，CLI 也可用 `/adaptive-workflow` |
| [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.md) | `~/.dsh/skills/` | `.dsh/skills/` | `/adaptive-workflow` |

例如，Claude Code 的用户级入口是 `~/.claude/skills/adaptive-workflow/SKILL.md`。如果多个客户端已从 `.agents/skills/` 发现该技能，不要重复安装。升级时请在原安装位置更新整个技能目录，包括 `references/` 下的新文件，保留原有数据库和个人配置。

Codex 用户也可以直接发送以下请求。

```text
请用 $skill-installer 安装 https://github.com/Aktinos/adaptive-workflow/tree/main/skills/adaptive-workflow
```

## 使用

新开一个会话，直接说明任务即可。是否自动调用取决于客户端、任务描述和当前指令。建议同时使用[简短的触发规则](examples/AGENTS.md)。Claude Code 用户可以把示例单独保存为 `~/.claude/rules/adaptive-workflow.md`，其他客户端可将其追加到对应的指令文件。升级时检查旧规则，避免重复添加。安装包不会改动已有配置。

各客户端的检查方法、可选规则路径与重复安装排查见[兼容性说明](docs/compatibility.md)。

## 怎样判断它有没有帮到你

同样一句“计算收敛了，能交吗？”，放在两个项目里，合适的回答应该有所不同。

如果只有一张残差图，助手可以问：“这次验收看哪个量，允许多大偏差？把任务书里那一行给我就行。残差小只说明迭代满足了停止条件。”

如果项目里已经写明实测位移是 2.00 mm，计算结果是 1.90 mm，允许相对偏差 3%，就应当直接指出偏差为 5%，当前未达标。再问用户要同一份数据只会增加工作。

[对话评价方法](tests/conversation-evaluation.md)把选择、解释和下一步分开检查，另记错误和未验证的部分。

## 与其他技能配合

如果本机已经安装 [Matt Pocock 的技能](https://github.com/mattpocock/skills)，助手可以在需要时选用 `diagnosing-bugs`、`prototype`、`tdd` 或 `grilling`。例如，重复发生的导入错误适合先做最小复现。只改一个标签通常用不到这些步骤。

[Pstack](https://github.com/cursor/plugins/tree/main/pstack) 的 `reframe` 和 `sharpen` 由用户手动启动。日常工作中，助手会先用简短的例子解释术语、补充验收条件。如果值得进一步梳理，助手可以推荐一条带有本次任务摘要的命令。装了官方插件的 Claude Code 用户可以直接发送这条命令，普通的“可以”无法代替[手动调用](https://code.claude.com/docs/en/skills)。

安装包只包含本项目的文件。第三方技能可选，是否调用还取决于客户端权限和任务要求。详见[外部技能衔接](skills/adaptive-workflow/references/companions.md)。

## 本地经验库

每条记录包含适用条件、做法、例外、验证方式和实测依据。默认只自动记录已经验证且去掉项目细节后仍有用的方法。个人偏好和项目约定若要扩大适用范围，需要先征得用户同意。

即使技能文件共用，四个客户端默认也各自保存经验。Antigravity 的本地 IDE 和 CLI 共用一份。**同一客户端下的不同项目共用用户级数据库。** 2.0 版 Codex 数据仍在原位置，无需迁移。

在技能的安装目录内运行以下命令可以检查存储位置。将 `claude` 换成 `codex`、`antigravity` 或 `dsh` 即可检查其他客户端。手动调用共享目录里的脚本时必须指定 `--client`。

```sh
python -I -X utf8 scripts/experience.py --client claude where
python -I -X utf8 scripts/experience.py --client claude list --all
```

首次写入才会创建 SQLite 文件。脚本本身不联网，数据以明文保存在本地。助手读取的内容会进入当前对话的上下文。请勿写入密钥、身份信息、内部资料或原始对话。输入检查只能识别一部分敏感内容。

可以请助手查看、修订、停用或删除一条经验。卸载时移除技能目录和自行追加的触发规则即可，数据库会保留。各端的默认路径和命令见[经验管理说明](skills/adaptive-workflow/references/experience.md)。

## 测试

在仓库根目录运行以下命令。

```sh
python -m unittest discover -s tests -v
```

测试使用临时目录，覆盖四端经验库隔离、旧版数据兼容、跨进程读取、并发更新、停用、恢复和删除。另有一组[对话检查用例](tests/resource-scenarios.md)，可以在新会话里检查助手何时索取材料、何时自行查找或制作参考。

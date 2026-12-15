# Adaptive Workflow

Adaptive Workflow 是一个处理复杂任务的 Codex Skill。遇到不确定的地方，Codex 会先查资料或做个小实验。如果几种方案都可行，选择又会影响结果，它会说明各自的取舍，给出建议，再请你决定。经过验证的通用方法可以保存在本机，供下一次对话查阅。

## 缘起

这个项目起源于 xQc 和两位 AI 从业者 Lauren（Poteto）、Thariq 的一次直播对谈。当时 xQc 正在用虚幻引擎 5 做一款恐怖游戏。他花了不少时间调整教室的画面，谈到玩家在教室里究竟要做什么，玩法还没想清楚。

Lauren 建议先把最有意思的那一小段做出来，亲手试几轮。xQc 说，他需要先看到一个满意的房间，才容易想象接下来的情节。Thariq 提了个折中的办法，让模型在后台继续做场景，同时做一个很粗的小游戏试手感。

这段讨论后来写进了 Skill。做原型之前，先弄清楚要验证什么。想看房间有没有压迫感，一张画面就可能够用。想知道逃脱过程好不好玩，就得有一段能上手试的玩法。

仓库把对谈中有关参考资料、快速原型、任务分工和反馈的建议整理成了 [Codex 工作规则](skills/adaptive-workflow/SKILL.md)。经验库、版本检查和下面的测试用例是后续独立实现的部分。项目由个人维护，与对谈参与者及其所在机构无隶属关系。

## 一个例子

假设你要做一个本地报价工具，两个窗口可以同时编辑同一张报价单。销售希望最后一次保存生效，财务担心价格被覆盖。

Codex 可以先把分歧说具体。

> 两个窗口打开时都是 100 元。甲先存了 110 元，乙随后存了 120 元。原单上应该保留哪个价格？我建议保留 110 元，把 120 元另存为副本，并提示乙核对。

确定规则后，测试也就有了明确的预期。两个进程都读到原来的 100 元，再分别保存。关掉程序重新打开，检查原单和副本的价格，并确认修改副本不会影响原单。

保留哪一份报价由这个项目决定。让两个进程从同一版本开始写入，再重新打开文件核对结果，这个测试方法可以用在其他项目里。

## 安装

使用经验库需要 Python 3.9 或更高版本，只依赖标准库。

**通过 Codex 安装**。在 Codex 中发送以下请求。

```text
请用 $skill-installer 安装 https://github.com/Aktinos/adaptive-workflow/tree/main/skills/adaptive-workflow
```

**手动安装**。从 [Releases](https://github.com/Aktinos/adaptive-workflow/releases) 下载 `adaptive-workflow.zip`，解压后把整个 `adaptive-workflow` 文件夹放入以下一个位置。

| 使用范围 | 安装目录 |
| --- | --- |
| 当前用户的所有项目 | `~/.agents/skills/adaptive-workflow/` |
| 单个项目 | `<项目根目录>/.agents/skills/adaptive-workflow/` |

检查安装目录下是否直接包含 `SKILL.md`。打开新会话，在技能列表中查找 `adaptive-workflow`。如果尚未出现，重启 Codex。

## 使用

可以直接说明任务，由 Codex 判断是否调用。需要明确使用时，在请求里写 `$adaptive-workflow`。

希望在复杂任务、验证失败或收到纠正时更稳定地触发，可以把 [示例规则](examples/AGENTS.md) 追加到项目的 `AGENTS.md`，或追加到用户级的 `~/.codex/AGENTS.md`。请保留已有内容。设置了 `CODEX_HOME` 时，用户级文件位于该目录。安装包不会替你改动这些文件。

简单的翻译、格式转换和明确的小改动通常可以直接完成。是否调用取决于任务描述、当前指令和模型判断。

有关安装位置和指令优先级，参见 Codex 的 [Skills 文档](https://developers.openai.com/codex/skills/) 和 [AGENTS.md 文档](https://developers.openai.com/codex/guides/agents-md/)。

## 本地经验库

首次写入时，脚本会创建 `~/.codex/adaptive-workflow/experience.sqlite3`。设置了 `CODEX_HOME` 时使用该目录下的相同相对路径。库按用户存放，即使只在一个项目中安装 Skill，也要留意跨项目复用的范围。

每条记录说明适用条件、具体做法、例外、验证方式和依据。默认只自动记录已经实测且去掉项目细节后仍有用的方法。扩大个人偏好或项目约定的适用范围，需要先征得用户同意。

数据库在本地以明文保存。脚本本身不联网。Codex 读取的记录会进入当前任务的上下文。请勿写入密钥、个人资料、内部数据或原始对话。输入检查只能识别一部分敏感内容。

可以直接请 Codex 列出、修订、停用或删除某条经验。也可以在安装目录中查看全部记录。

```sh
python -I -X utf8 scripts/experience.py list --all
```

卸载时移除技能目录和追加的触发规则即可。已保存的数据库会保留。更多操作见 [经验管理说明](skills/adaptive-workflow/references/experience.md)。

## 测试

在仓库根目录运行以下命令。

```sh
python -m unittest discover -s tests -v
```

测试为子进程设置临时的 `CODEX_HOME`，覆盖跨进程读取、并发更新、过期版本、停用、恢复和删除。它们检查本地存储行为。模型是否会在具体对话中主动提问，需要另行观察。

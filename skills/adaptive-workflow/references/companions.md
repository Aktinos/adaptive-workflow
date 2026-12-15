# 需要专业工作流时

先看当前会话列出的名字、说明和授权。只在目标匹配且能执行时调用。优先使用客户端的原生技能入口，保留它提供的命名空间，例如 `mattpocock-skills:diagnosing-bugs`。没有安装就沿用本技能中的做法，不搜索用户的其他目录，不把网上的说明当成本机工具。被拒绝后不要换路径强行读取。

## Matt Pocock

- **diagnosing-bugs**。故障难以复现、性能退化或同一错误反复出现。给出期望结果、已观察到的症状和一个可重复的检查。不要把私有日志或凭据带出项目。
- **prototype**。需要亲手操作才能判断的界面或状态转换。指定要回答的一个问题和最小交互。没有权限时略过会改变分支、提交或写入工单的步骤。
- **tdd**。用户需要从行为定义接口、添加回归保护或采用测试驱动开发。保留已有约束和测试边界。接口结构本身有问题时再用 **codebase-design**。
- **grilling**。用户明确要求仔细推敲复杂计划，能接受多轮问答时使用。只缺一个输入就直接问，不进入完整访谈。不得因技能要求而自行派遣未获授权的代理。

来源与安装说明见 [mattpocock/skills](https://github.com/mattpocock/skills)。只使用当前客户端允许模型调用的条目。

## Lauren Tan 的 Pstack

[reframe](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/skills/reframe/SKILL.md) 和 [sharpen](https://github.com/cursor/plugins/blob/f99500fad55ea7f3fd1e54fc392364c0762321bc/pstack/skills/sharpen/SKILL.md) 标明只允许用户主动启动。不要绕过这个限制。平时直接按下列方法帮助用户，不要声称运行过上游技能。

- 描述含糊时，找出用户想观察或控制的量，用两个具体例子说明术语之间的区别，再用原来的约束写出简短需求。仍有歧义才问。
- 方法不明确时，确定要处理的材料、最可能出错的步骤和独立验证办法，缩小第一次试验的范围，不扩大任务。用户要结果时继续做。

只有当用户希望深入整理术语或重写提示，并已安装相应插件时，才提示 Claude Code 的显式入口 `/pstack:reframe` 或 `/pstack:sharpen`。[Pstack 安装说明](https://github.com/cursor/plugins/tree/main/pstack)。

## 如何结束衔接

给专业技能的上下文只包含本次目标、已确认的决定、不可改变的约束及验收方法。专业技能做完，复核结果并接着完成用户原来的任务。同一问题不要在多个技能之间往返。

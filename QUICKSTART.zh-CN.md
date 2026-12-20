# flyfishEmotion 0.1.0 中文快速上手

正式名称为 **flyfishEmotion**；Python 导入名、CLI 命令及 skill 机器标识保留小写 `flyfishemotion`。

**实验版本 v0.1.0；MIT + NO CLAUDE (MITNC-1.0) 源码可用；尚未评估真实模型写作收益。**

它不是“多加几个情绪词”，而是让明确选择的情绪改变注意、问题、取舍、人物行动、论述顺序和节奏。支持**普通/非虚构写作、文学创作、学术论文表述与审稿**，同时覆盖中文和英文。运行时仅依赖 Python 3.9+ 标准库。

## 无需安装即可使用

在项目根目录运行：

```sh
python3 -m flyfishemotion --version
python3 -m flyfishemotion validate examples/academic.zh.json
python3 -m flyfishemotion compile examples/academic.zh.json --task-file examples/academic-task.txt > academic-controls.zh.txt
python3 -m flyfishemotion compile examples/nonfiction.en.json --task 'Write a clear meeting summary.' --language zh
python3 -m examples.callback_demo
python3 -m unittest discover -s tests -v
```

把生成的控制提示作为获得授权的上下文交给任意 agent，位置低于宿主政策。任务已包含在提示中。`language` 只能是 `zh` 或 `en`，会改变控制指令本身的语言，不只是附加“请用中文回答”。输入和来源可以是另一种语言；不强制短句，保留技术标识、LaTeX 和引用。

只用协议也可以：读取 [SKILL.md](flyfishemotion/portable/SKILL.md) 及其旁边的 [中文协议](flyfishemotion/portable/PROTOCOL.zh-CN.md)。这不是 Hermes 插件，不会自动安装技能。手工遵循提示不能声称执行过验证器。

## Python 接入：实际同步回调

```python
from flyfishemotion import Config, preset, compile_prompt, run

state = preset("anger", session_id="draft-1")
state2 = state.update({"tension": -10}, decay=0.2)
config = Config(state=state2, adapter="academic", language="zh")
prompt = compile_prompt(config, "说明 $y=ax$ 的假设和局限，不编造实验。")

def my_model(prompt):
    # 替换为你自己的同步模型/SDK/HTTP 调用，返回文本。
    return "回调已执行；这里没有调用真实 LLM"

answer = run(config, "说明 $y=ax$ 的假设和局限。", my_model)
```

`run` 真正调用回调一次；异常向上传递，无自动重试；拒绝异步回调或非字符串返回。回调拥有自身宿主权限，**不是沙箱**。回调 smoke 只证明接线可执行，**不证明模型质量、中英双语生成质量或论文质量**。

## 情绪与感受

六个核心轴：arousal、valence、tension、curiosity、empathy、impatience；可选 playfulness、obsession、cruelty、shame_sensitivity。除 valence 为 -100..100，其他为 0..100。数值必须有限，不接受 bool、未知轴或静默丢弃输入。

更新公式：`clamp(基线 + (旧值-基线)*(1-decay) + 显式增量)`。每次调用是一个显式 tick，不按墙钟自动更新。默认 decay=0.1；更新结果截断，输入越界直接拒绝。命名感受的意图一直保留到显式替换，数值衰减不会自动取消它。想取消命名视角时用新 State/from_dict 显式设 `feeling="neutral"`。单独设置 feeling 只改变语义标签；要同时应用预设轴值用 preset。每次返回新的会话状态，无全局会话变量。

预设包括 neutral、curious、warm、urgent、playful、skeptical，以及可选负向 **anger、sadness、fear、anxiety、disgust、shame、guilt、envy、jealousy、loneliness、grief、bitterness、resentment**。它们有不同语义：羞耻关注暴露与评价，内疚关注行为责任，哀伤关注不可逆缺席，苦涩关注落空期待。不是简单把 valence 调低。默认 neutral，不自动注入负面情绪、不强制极端、不强行积极收尾。这是设计参数，不是心理诊断或心理学验证模型。

```sh
python3 -m flyfishemotion preset
python3 -m flyfishemotion preset grief --session-id story-1 > state.json
python3 -m flyfishemotion update state.json --deltas examples/feedback.json --decay 0.2 > next-state.json
```

状态文件不是完整配置；将状态放在配置的 `state` 字段下再 compile。所有 CLI 输出写 stdout，不自动覆盖输入。需要持久化时由调用方指定输出路径。

## 论文的专门边界

`adapter="academic"` 调节动机呈现、论述节奏、问题显著性、替代假设和审稿语气，**强烈语气不等于强证据**。保留不确定性、LaTeX、引用与承重条件；不捏造数据/引用，不无证据强化确定性，不删掉结论依赖的假设。不把小说钩子和悬念塞进论文结论。

真实论文默认 preserve；subjective 只允许有归属的观点。探索时可以改变假设，但必须作为带标签的反事实/玩具模型/虚构演示，不覆盖原证据，不当作真实结果。负向情绪可以凸显局限、失衡或未决问题，但不能编造风险或攻击作者。这不是完整论文生产系统。

## 事实允许改变，但必须显式选择

- `preserve`：默认，世界事实不变；
- `subjective`：世界事实不变，单独的 beliefs 可改变有归属人物的信念；
- `branch`：须明确来源 ID、不同的分支 ID、范围 fiction/counterfactual/toy-model、可改字段 ID 白名单和输出标签。锁定字段、未知/越界字段、缺失范围/标签一律拒绝；原始事实保持不变。

```sh
python3 -m flyfishemotion facts examples/branch.json --patch examples/branch-patch.json > branch-artifact.json
python3 -m flyfishemotion facts examples/fiction.zh.json --patch examples/empty-patch.json --beliefs examples/beliefs.json
```

字段如 `meeting.time` 是扁平 ID，不是路径；替换整个字段值。`apply_fact_patch` 对深拷贝应用结构化补丁，不自动分析或认证模型自由文本。要用改变后的分支事实编译提示，请按英文 README 的 `replace(cfg, facts=branch["facts"])` 示例显式建立新配置并保留补丁记录。模型输出是否保留标签、引用和事实，仍需宿主/人工验证。

情绪不控制证据、事实授权、工具授权和记忆授权；高情绪绝不自行升级权限。模式字段不是安全隔离。

## 本地安装与分发资源

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/flyfishemotion resource SKILL.md
.venv/bin/flyfishemotion resource PROTOCOL.zh-CN.md
```

仅安装到项目虚拟环境，不安装任何全局技能。构建可能需要 setuptools；安装后的运行时不需要第三方依赖。便携协议随 wheel/sdist 包含，可通过 `resource_text` 读取。

示例 `examples/{nonfiction,fiction,academic}.{en,zh}.json` 覆盖三类写作×两种语言。会议材料与代数前提均为原创合成示例，不来自用户私有记忆。测试涵盖真实编译、CLI、同步回调、数字/模式校验、Unicode、分支隔离和资源读取；没有声称完成真实 LLM 生成质量、中英写作质量或 Hermes 插件测试。

采用 [MIT + NO CLAUDE (MITNC-1.0) 许可证](LICENSE)。允许按许可证商用、修改和再分发；没有任何正确性或适用性保证。

GitHub：https://github.com/flyfish1097292931-png/flyfishEmotion

```sh
python3 -m pip install "git+https://github.com/flyfish1097292931-png/flyfishEmotion.git"
flyfishemotion --help
```

代码、文档与合成示例在作者指导下由 Hermes Agent 辅助开发；未包含个人记忆、凭证或未发表研究。不自动安装或启用任何 agent 全局技能。

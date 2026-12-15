# SpecPowers

> 桥接编排插件 — 在 OpenSpec + superpowers 之上叠加**结构一致性门禁**与**实时卡转人工**。

[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Version](https://img.shields.io/badge/version-3.1.2-blue)]()

SpecPowers 是一个通用 AI 编码 agent 插件。它不重写任何框架引擎，只编排 OpenSpec、superpowers 两套框架的原生能力，补上它们都没有的两条硬约束：

- **结构一致性门禁** — AI 写代码不能"无中生有"建目录/加依赖
- **实时卡转人工** — 遇到不确定性立刻暂停等人工判定，不静默跳过

> 🧪 **质量保障**：434 个测试用例守护清单/文档/工件推导契约一致性（用例数与清单版本由测试自动校验同步）。

> 📖 **完整指南**：前置依赖详解、四条路径对比、架构、项目结构等完整内容见 [docs/GETTING-STARTED.md](docs/GETTING-STARTED.md)。

---

## 支持平台

SpecPowers 支持两类安装方式，按你的 agent 选择：

| Agent | 安装方式 | 入口调用 |
|-------|---------|---------|
| **ZCode** | 插件市场（推荐） | `/specpowers:specpowers-init` 或 `/specpowers-init` |
| **Claude Code** | 插件市场（推荐） | `/specpowers:specpowers-init` 或 `/specpowers-init` |
| **Codex CLI** | 插件市场（推荐） | `/specpowers:specpowers-init` 或 `/specpowers-init` 技能直调（四端统一） |
| **WorkBuddy** | 插件市场（推荐）；pip 亦可 | `/specpowers:specpowers-init` 或 `/specpowers-init` |
| Cursor | pip + `specpowers init --integration cursor` | 技能目录 + AGENTS.md 引导 |
| GitHub Copilot | pip + `specpowers init --integration copilot` | 技能目录 + AGENTS.md 引导 |
| Windsurf | pip + `specpowers init --integration windsurf` | 技能目录 + AGENTS.md 引导 |
| 其他任意工具 | pip + `specpowers init --skills-root <路径>` | AGENTS.md 引导（v2.6.0 零枚举接入） |

> 插件市场方式享受完整体验（8 个阶段技能，slash 直调 `/specpowers-xxx`，四端统一入口 + SessionStart 依赖检测）；pip 方式把 10 个技能复制到对应 skills 目录并在项目根 `AGENTS.md` 写入引导段（幂等标记段，引导 agent 按流水线执行），功能等价但无原生 slash 入口。

## 安装

### 方式一：插件市场（推荐 —— ZCode / Claude Code / Codex / WorkBuddy）

四家的插件结构同构，本仓库已内置四份宿主清单（插件目录内 `.zcode-plugin/`、`.claude-plugin/`、`.codex-plugin/`、`.codebuddy-plugin/`）与四份市场入口清单（仓库根 `marketplace.json`、`.claude-plugin/marketplace.json`、`.agents/plugins/marketplace.json`、`.codebuddy-plugin/marketplace.json`）。把本仓库添加为插件市场源后安装：

```bash
# ZCode
/plugin marketplace add https://github.com/john-weiwei/SpecPowers
/plugin install specpowers

# Claude Code
/plugin marketplace add https://github.com/john-weiwei/SpecPowers
/plugin install specpowers@specpowers-marketplace

# Codex CLI（GitHub 简写；安装走插件面板，CLI 无 install 子命令）
codex plugin marketplace add john-weiwei/SpecPowers
# → 之后在 ChatGPT 桌面端 / Codex 插件面板（Plugins Directory）安装并启用 specpowers

# WorkBuddy
/plugin marketplace add john-weiwei/SpecPowers
/plugin install specpowers@specpowers-marketplace
```

插件内嵌 `specpowers_cli` bridge 包（仅依赖 Python ≥ 3.11 标准库）。装好插件即可直接用 `/specpowers-init` 开始（pip 方式才需要先跑安装器命令 `specpowers init`，见下）。

### 方式二：pip（Cursor / Copilot / Windsurf 等无插件市场的工具）

这些工具不支持插件市场，需通过 pip 安装并在项目里初始化（复制 10 个技能到对应 skills 目录 + 在项目根 `AGENTS.md` 写入引导段）；不在列表内的任意工具用 `specpowers init --skills-root <路径>` 指定自己的技能目录（v2.6.0）：

```bash
# 安装
pip install git+https://github.com/john-weiwei/SpecPowers.git@v3.1.2
# 或本地开发：cd 进仓库目录后 pip install -e .

# 验证
specpowers --version
# → SpecPowers CLI v3.1.2

# 在目标项目里初始化（自动检测 agent 类型）
cd my-project
specpowers init                        # 自动检测 AI agent
specpowers init --integration cursor   # 或指定：cursor/copilot/windsurf/codex/zcode/claude
```

**运行依赖**：Python ≥ 3.11（仅 stdlib，零 pip 依赖）、Git ≥ 2.30。

## 前置编排依赖（重要）

SpecPowers 是**桥接层**，编排以下外部能力。安装本插件前请先就绪：

| 依赖 | 类型 | 影响阶段 | 必需性 | 安装方式 |
|------|------|---------|--------|---------|
| **OpenSpec CLI** | 命令行工具 | archive（归档） | 必需 | `npm install -g @funneler/openspec` |
| **superpowers 插件** | agent skill 包 | propose / apply（explore 引擎内置于 explore 契约、review 用内置 specpowers-review 技能，均随插件分发无需预装） | 推荐 | `/plugin install superpowers` |

**自动检测**：插件内置 SessionStart hook，会话启动时自动检测上述依赖，缺失会在首条回复中提示安装方法——无需手动检查（ZCode / Claude Code / Codex 均生效；Codex 侧 hook 需通过信任审核后运行，未信任时自动跳过，可按下方命令手动确认；WorkBuddy 首版暂不注册 hooks，需手动确认）。同一 hook 还会**只读探测活跃需求**（v2.3.0）：检测到未完成的特性流水线 / auto 断点 / 未归档 change 时，在首条回复中提示续跑入口；零活跃零噪音，跨机接管（runtime/meta 本机私有而工件共享）时同样提示。

**WorkBuddy 技能行为异常时先验 CLI 可达**（v2.5.1）：确定性层命令（状态跃迁/设计文档登记）经 `python -m specpowers_cli.bridge.facade <子命令>` 调用，包不可达时改用包装脚本（pip 安装形态位于 `.workbuddy/skills/specpowers/bin/specpowers.bat`，插件市场形态位于插件目录 `scripts/specpowers_cli/bin/`，详见主技能 SKILL.md「执行方式」节）；CLI 不可达时未初始化拦截、propose 登记校验等确定性兜底全部缺位，症状即技能"不守约"——先执行 `specpowers.bat status --root .` 确认 CLI 正常，再检查技能正文是否为 v2.5.1+（跨端契约定位与 explore 硬性产出契约自该版本起生效）。

手动确认（可选）：
```bash
openspec --version          # OpenSpec CLI 可用性
# superpowers 插件在 agent 的插件管理界面查看
```

> - 未装 OpenSpec CLI：仅 archive 阶段会拒绝执行（提示安装），其余阶段正常。
> - 未装 superpowers：propose/apply 会降级为纯提示词引导（无原生 skill 加持），功能可用但体验打折；explore 引擎内置于 explore 契约、review 用内置 specpowers-review 技能，均不受影响。

---

## 快速开始

### 1. 生成项目原则 + 基线（每个项目一次性）

```
/specpowers-init
```

agent 自动读取 `templates/constitution-template.md` 内联生成 `.specpowers/constitution.md`（插件自包含，无需外部依赖），并扫描项目结构生成 `.specpowers/baseline.json`。

> **忘了先 init？没关系（v2.5.0 起）**：直接调用 `/specpowers-explore` / `/specpowers-propose` / `/specpowers-fast` / `/specpowers-apply` / `/specpowers-archive` 时，技能会先检查 `.specpowers/constitution.md` 与 `.specpowers/baseline.json`——任一缺失即告知你并自动执行上面的初始化流程，完成后带着原输入继续目标阶段；确定性层在命令入口同步兜底，未初始化不会静默劣化（如 propose 读不到 constitution 自行编原则）。显式 `/specpowers-init` 仍是最推荐的开局方式（可第一时间确认项目原则再开工）。

> pip 方式用户需先在项目里跑安装器命令 `specpowers init`（见上方"安装 → 方式二"，复制技能目录并写入 AGENTS.md 引导段）；插件市场用户装好插件即可直接用 `/specpowers-init`。

### 2. 启动特性开发

> **新用户只需理解一个决策点**——四个启动入口怎么选；后续流转阶段（apply / archive）无需记忆，会话启动探测与各阶段完成提示会告诉你下一步敲什么。

| 场景 | 入口 |
|------|------|
| 需要探索 | `/specpowers-explore "需求"` |
| 直接开写 | `/specpowers-propose "需求"` |
| 小改动 | `/specpowers-fast "需求"` |
| 已有定稿设计文档，全流程自动 | `/specpowers-auto "设计文档路径"` |

### 3. 执行任务（apply）

```
/specpowers-apply
```

propose 生成 tasks.md 后，apply 接管执行：提示选择执行方式 → **结构门禁**比对 git diff 与 baseline.json（三态判定：通过 / 转人工 / 打回）→ 调用 superpowers 能力池执行编码。详见下方 [apply 阶段详解](#apply-阶段详解)。

### apply 阶段详解

apply 是流水线的**执行核心**，组合了两件事：

**1. 结构门禁（SpecPowers 独有）**

apply 启动时比对 `git diff`，两道检查：

- **结构基线比对**：与 `baseline.json` 对照，发现 AI 代码"无中生有"建目录/加依赖时，三态判定：

| 判定 | 触发条件 | 行为 |
|------|---------|------|
| ✅ 通过 | 改动在已知结构内 | 继续执行 |
| ⚠️ 转人工 | 新建目录/新依赖类型/新模式 | 标记，archive 时人工确认 |
| ❌ 打回 | 明显结构违规 | 拒绝继续 |

- **修改范围比对**（v2.3.0）：propose 在 tasks.md 声明「修改范围：」路径前缀，门禁将实际改动与之做前缀比对，越界文件**转人工**裁决（放行并更新声明 / 回退改动）——把"转人工"从"新结构"细化到"越界改动"；流水线工件（`openspec/`、`.specpowers/`、`docs/specpowers/`）自动豁免

**2. 能力池调度（superpowers）**

根据 tasks.md 顶部注释块的推荐，apply 启动时提示用户选择执行方式，然后调用对应的 superpowers 技能：

| 执行方式 | superpowers 技能 | 说明 |
|---------|-----------------|------|
| conductor | `executing-plans` | 顺序执行所有任务（默认） |
| worktree | `using-git-worktrees` | 隔离工作区并行开发 |
| subagent | `subagent-driven-development` | 每个任务一个 AI 子代理 |
| TDD | `test-driven-development` | 红-绿-重构循环 |

> propose 给出推荐方式，用户最终选择。fast 模式禁 worktree/subagent。

### 4. 收尾

```
/specpowers-archive
```

### 5. 归档前调整需求（多轮迭代）

**归档前，所有调整都视为同一个需求的新迭代轮**，记录进当前 change 目录的同一个 spec 文件；归档即宣告需求终结、开启全新需求：

- **人工模式**：直接重入 `/specpowers-propose "调整描述"`（场景/范围调整）或 `/specpowers-explore`（方案变更）——识别到未归档的活跃需求时会与你确认开启新迭代轮，feature 锁定不变，spec 增量修订、tasks 分轮演进（已完成任务保留、被调整作废的任务留痕）；方案变更轮 v2.7.0 起**不再改写基线设计文档**，改为在 change 目录新落 `design-round-<N>.md` 简易设计文档（只写本轮增量：输入/方案对比/详细设计变更点/修改范围增量，归档时随 change 整体归档）——省 token 关键：基线冻结不再逐轮重读重写整份文档，且设计文档的唯一下游消费者 propose 的迭代轮读取清单同步锁死（现有 proposal + 最新 design-round，基线仅按需局部查阅）
- **auto 模式**：重入 `/specpowers-auto`（新文档 / 原文档 / `--instruction "口头调整"`），自动三分判定全新（fresh）/ 续跑（resume）/ 迭代轮（iterate）

> 注意：**归档前所有调整都归属当前需求**（slug 即身份，per-feature 判定）——想调整需求 A 就重入 A 的入口（多活跃时命令带 `--feature <A>`）；auto 的新文档输入归属其判定目标需求，不会被其他活跃需求误接管。

> **会话粘滞（v2.7.0；v2.8.0 多活跃）**：对话中用过 specpowers 技能且有活跃需求时，后续消息默认先做相关性判定——相关消息按锚点命中的需求走流程（命中哪个需求就按哪个需求的阶段契约处理）、无关消息照常回答+末尾一行活跃需求清单提醒、拿不准一律按相关；解除条件 per-feature（归档/reset 仅解除该需求）。ZCode/Claude/Codex 由 UserPromptSubmit hook 逐轮注入锚点行（**每活跃需求一行**，前台标注，≤3 全列，零活跃零注入），WorkBuddy/pip 形态靠技能正文条款。与「每阶段开新会话省 token」不冲突：粘滞是**对话内不跑偏**，跨阶段换会话建议不变。

### 6. 多活跃需求并行（v2.8.0）

多个需求可以**同时活跃、各自推进、归档时机独立**——不必做完一个再做下一个：

- **开第二个需求**：A 进行中直接 `/specpowers-explore "新需求描述"`，A 自动转后台（需求状态随各自 change 目录走，互不覆盖；活跃性由 `openspec/changes/` 目录扫描推导）；slug 命中已有活跃需求会被识别为该需求的续作（explore 重入会引导走 propose/迭代轮）
- **续推某个后台需求**：对话里说「继续做 X」→ 模型按粘滞锚点命中 X，命令显式带 `--feature X`；`facade switch <slug>` 可纯切前台（前台 = 最近操作的需求，由 change 目录 meta `last_touched` 推导）
- **多活跃保护**：推进/破坏性命令（apply/archive/reset/auto 系列/record-*）未指名会被确定性层**拒绝并列出活跃需求与各自阶段**，模型带 `--feature` 重试——不会写错需求；只读命令（status/auto-status）多需求全输出
- **归档互不影响**：`/specpowers-archive --feature <slug>` 仅终结该需求（change 目录归档 + 该需求 auto_base 清理），其余活跃需求照常，前台自动切到剩余最近操作者；`/specpowers-maintain reset --feature <slug>` 同理按需求放弃（v3.0.0 起为破坏性删除——清除该需求 change 目录与 auto_base 分片，非 CI 须 `--force` 确认）
- **归档按序**：多个需求改动**同一 capability** 的规格时，归档是短临界区、按序执行——后归档方负责对齐主规格（openspec 的 delta 合并按 requirement 逐条应用，不同 requirement 天然不冲突；同 requirement 双改属真实规格冲突，需人工裁决）
- **单需求体验零变化**：只有一个活跃需求时，所有命令照旧不带参数（缺省作用于前台）

> 前台与多会话：前台 = `last_touched` 最大的需求（v3.0.0 起由 change 目录 meta 推导，不落盘），「最近操作谁谁就是前台」；不同需求开不同会话并行推进时，各自只写自己 change 目录的 meta，无争抢写点。旧项目（含 `state.json` 的 v2.x 项目）首条命令自动迁移（meta 齐全化 + runtime.json + `state.json.bak` 留底），幂等无感。

### 💡 省 token 建议

各阶段状态**全部工件化**（v3.0.0 起活跃/阶段/轮次/前台由 `openspec/changes/` 目录与 change 目录 meta 推导，本机过程量落 `.specpowers/runtime.json`），阶段间不依赖对话记忆——因此人工模式推荐**每阶段完成即开新会话**再触发下一条命令：长会话中上下文逐轮累积并重复计费，是 token 消耗的主因；新会话只加载当阶段契约，会话启动探测（v2.3.0）会自动提示续跑入口，跨机接管同样支持。`/specpowers-auto` 无人值守模式例外（单会话直通是其设计）。此外，v2.3.1 起契约已分层按需加载（auto 迭代轮 / review 编排等低频细则不再预载入上下文）。宿主支持 prompt 缓存时，固定的指令前缀可按缓存价计费，建议同一需求内避免频繁切换模型。

---

## 流水线

```
init ─▶ ready ─┬─ explore → propose → apply → archive → ready
               ├─ propose ──→ apply → archive → ready
               ├─ auto ─── 无人值守驱动上述阶段（含 specpowers-review 审查，默认不归档）──▶ ready
               ├─ fast → 用户编码 → apply → archive → ready
               └─ 迭代重入 ─→ 归档前任意阶段重入 propose/explore（或 auto 重入），
                              目录推导自动识别迭代轮：feature 锁定不变，
                              spec 增量修订 + tasks 分轮演进（归档即新需求）
```

> **v2.0.0**：阶段重命名 constitution→init、brainstorm→explore、build→apply；specify+plan 合并为 **propose**（一次生成 proposal.md + spec.md + tasks.md 三件套，存储路径不变）。旧项目 `state.json` 自动惰性迁移，无需 reset。
>
> **v3.0.0**：`state.json` 退役——活跃/阶段/轮次/前台全部由 `openspec/changes/` 工件推导（目录扫描 + change 目录 meta + `.specpowers/runtime.json`），旧项目首次任意命令自动迁移，无需任何手动操作。

### 阶段技能详解（v2.4.0 起 9 条命令转为技能，slash 名不变）

| 技能（slash 名不变） | 依赖 | 做什么 | 产物 |
|------|------|--------|------|
| `/specpowers-init` | — | 内联生成项目原则（质量/测试/UX/性能，插件自包含），同时扫描顶层目录、依赖清单、源码目录规律 → 结构基线 | `.specpowers/constitution.md` + `.specpowers/baseline.json` |
| `/specpowers-explore "需求"` | init | 按 explore 契约内联的探索引擎细则静默探索项目 → 2-3 方案统一维度对比 → 唯一推荐 → 设计文档落盘（含数据流结论）→ `record-design-doc` 收口即建 change 目录 + meta 登记（v3.0.0 起）；未归档重入=同需求方案变更迭代轮（目录推导自动识别，基线设计文档冻结，方案变更轮落 design-round-N 简易设计文档） | `docs/specpowers/design/YYYY-MM-DD-{name}-design.md`（探索设计文档）+ `openspec/changes/<feature>/`（change 目录 + meta 登记，三件套仍归 propose） |
| `/specpowers-propose "需求"` | explore（或 ready） | 一站式生成 OpenSpec change 三件套：从设计文档提炼 proposal.md（含「## 数据流契约」）→ OpenSpec 场景格式 spec.md → superpowers `writing-plans` 瘦身 tasks.md（声明执行方式推荐：conductor / worktree / subagent / TDD）；未归档重入=同需求迭代轮（经确认开轮，spec 增量修订、tasks 分轮演进） | `openspec/changes/<feature>/proposal.md` + `specs/<capability>/spec.md` + `tasks.md` |
| `/specpowers-apply` | propose（或 ready+fast） | ① 提示用户选择执行方式（conductor/worktree/subagent/TDD）；② 结构门禁：结构基线比对（git diff vs baseline.json，三态判定）+ 修改范围比对（实际改动 vs tasks.md 声明，越界转人工）；③ 调用 superpowers 能力池执行编码 | 代码变更 |
| `/specpowers-archive` | apply | 三职责收尾：原则核查（constitution 合规）→ 产物标记 → 合体后校验（多分支合并时检查结构一致性）。full 与 fast 统一走 `openspec archive`（强依赖 openspec CLI），合并 delta 到主规格 + change 快照归档 | `openspec/specs/<capability>/spec.md`（主规格，fast 模式下 capability = feature）+ `openspec/changes/archive/`（快照） |
| `/specpowers-fast "需求"` | init | 优化模式入口：agent 判定需求是否为“小改动”（bugfix/单文件/纯配置/纯文案/纯重构），确认后跳过 explore/propose，直接编码 → apply → archive；v3.0.0 起自包含——入口即建 change 目录 + meta(mode=fast) | `openspec/changes/<feature>/checklist.md`（验收清单骨架 3-5 条，agent 填充）+ meta(mode=fast) |
| `/specpowers-auto "设计文档路径"` | ready（fresh 首轮；任意活跃状态可重入，三分判定 fresh/resume/iterate） | 无人值守模式入口：以设计文档为唯一权威输入，解析八要素（功能名/方案/调用链/必测场景/修改范围/编码约束/降级策略/硬性边界）后先做**需求澄清**（五维检查 → 推进深度上限：方案未定等缺陷不停摆，停靠 explore 产出未收敛草案待补结论），再依次驱动 init → explore → propose → apply → specpowers-review（内置审查技能），**任何轮次默认都不归档**（`--archive` 或手动 `/specpowers-archive` 显式收口，`--archive` 先过收口前置检查）；所有确认/门禁节点自动裁决并留痕，review 修复最多 2 轮，仅硬阻断才停；中断后重入即续跑；**归档前重入（新文档/原文档/口头指令）都是同一需求的新迭代轮**（feature 锁定、spec 增量修订、tasks 分轮演进），归档即新需求 | 汇总报告（澄清结论/产物清单/审查结论/编译测试/遗留风险） |
| `/specpowers-maintain` | — | 维护入口（按用户意图分流，自然语言调用无需参数）：重置流水线（v3.0.0 起为破坏性删除——清除目标需求 `openspec/changes/<slug>/` 目录 + auto_base 分片与 `.lock`，需留存走 archive，多活跃须 `--feature`，非 CI 必须 `--force` 确认，不丢 baseline）或刷新结构基线（重扫项目顶层目录/依赖/源码规律 → 覆盖 `baseline.json`） | reset 删除该需求 change 目录；基线刷新更新 `baseline.json` |

---

## 团队协作

| 文件 | Git 策略 | 说明 |
|------|---------|------|
| `openspec/changes/<feature>/proposal.md` | ✅ 提交 | proposal（方案提案，含数据流契约），团队可见 |
| `docs/specpowers/design/*-design.md` | ✅ 提交 | specpowers-explore 探索产出的设计文档，团队可见 |
| `openspec/changes/<feature>/specs/<capability>/spec.md` | ✅ 提交 | spec（场景 + 验收条件），团队可见 |
| `openspec/changes/<feature>/tasks.md` | ✅ 提交 | tasks（可执行任务列表），团队可见 |
| `.specpowers/constitution.md` | ✅ 提交 | 项目原则全员一致 |
| `.specpowers/baseline.json` | ✅ 提交 | 团队共享结构基线 |
| `openspec/changes/<feature>/.specpowers-meta.json` | ✅ 提交 | 需求级登记（design_doc/mode/execution_mode/last_touched/created_at），随 change 目录提交——活跃/阶段/前台推导依据团队共享（v3.0.0 起） |
| `.specpowers/runtime.json` | 🚫 gitignore | 仅本机过程量（fallback_count/last_archive_ref），每人流水线独立；v3.0.0 起 `state.json` 退役后的唯一状态文件 |
| `.specpowers/.lock` | 🚫 gitignore | 仅本机有效 |
| `.specpowers/reports/` | 🚫 gitignore | 门禁判定报告本机留痕 |

---

## 本插件自身开销（诚实声明）

借鉴这批 harness 开源项目的共同文化：披露插件自身的成本与能力边界，不做单向宣传。

| 开销项 | 说明 |
|--------|------|
| SessionStart hook | 每次会话启动运行一次依赖检测（Python 子进程，通常亚秒级；hooks.json 以 bash 直调脚本，无中间包装进程） |
| 上下文占用 | 技能列表常驻系统提示（v2.9.0 起 10 个技能 ≈ 每会话 ~270 token，description 已按 ≤25 词精简）；SKILL.md 正文按需加载；各阶段 prompts 契约仅在该阶段加载，不常驻对话。auto 模式全流程串行多阶段，token 开销显著高于单阶段使用 |
| 门禁运行成本 | 结构门禁/修改范围比对 = 一次 git diff + 文本解析，毫秒级；真正的成本是**打回/转人工带来的返工轮次**——设计意图是"拦住比返工便宜"，小改动场景可能感到约束 |
| 测试维护 | 清单/契约一致性用例随版本增长，对插件自身的改动自由度是约束，换取升级安全 |

**门禁覆盖边界**：结构门禁拦的是"无中生有"的**结构变更**（新顶层目录/新依赖类型/新架构层目录）与**越界改动**（超出 tasks.md 修改范围声明），**不拦截**已声明路径内的代码质量缺陷——后者由 specpowers-review 审查与项目自身测试兜底。确定性校验只兜最低底线（如 explore 的设计文档登记只查"已登记"，不查探索质量），实质质量依赖 HARD-GATE 契约引导 + 人工 review 双层。

---

## 升级

已安装旧版本的用户，按安装方式选择升级命令：

### v3.0.0 破坏性变更须知（v2.x 用户必读）

v3.0.0 完成**状态机推导化收口**：`state.json` 删除退役，活跃/阶段/轮次/前台全部由工件（`openspec/changes/` 目录扫描 + change 目录 meta）推导。**升级零手动步骤**——旧项目首次执行任意命令（任意技能调用）自动完成迁移：

| 迁移步骤 | 自动行为 | 说明 |
|---------|---------|------|
| ① meta 齐全化 | features 中有 change 目录的条目 → 目录内补齐 `.specpowers-meta.json`（design_doc/mode/execution_mode/last_touched/created_at） | 需求级登记随工件走（✅ 提交，团队共享推导依据） |
| ② runtime 迁移 | 全局 `fallback_count` / `last_archive_ref` → `.specpowers/runtime.json` | 仅本机过程量（🚫 gitignore） |
| ③ 旧文件留底 | `state.json` 改名 `state.json.bak`；损坏时留底 `state.json.corrupted-<时间戳>` | 确认运行正常后 `.bak` 可人工删除；无 change 目录的孤儿条目丢弃并警告 |

迁移幂等（重复执行不重复写）。

**`facade iterate` 已删除**——人工迭代轮无需命令确认开轮，重入即由目录推导自动识别：

| v2.x 行为 | v3.0.0 行为 |
|-----------|------------|
| 重入 propose/explore 后跑 `facade iterate` 确认开启迭代轮 | 直接重入 `/specpowers-propose`（场景/范围调整）或 `/specpowers-explore`（方案变更），目录形态自动识别为迭代轮；spec 增量修订 / tasks 分轮演进 / design-round-N 简易设计文档语义不变 |
| `facade iterate` 子命令 | 已删除（调用报 unknown subcommand）；auto 模式 new-round 保留（仅落 auto_base.rounds） |

**`facade reset` 重定义为破坏性删除**（不再是「清状态回 ready、工件保留」）：

| v2.x 行为 | v3.0.0 行为 |
|-----------|------------|
| 清除 state 条目 + 锁，回到 ready，`openspec/changes/` 工件保留 | 删除 `openspec/changes/<slug>/` 整目录 + auto_base 分片——工件不保留，需留存走 `/specpowers-archive` |
| 非 CI 可直接执行 | 非 CI 模式必须 `--force` 确认；多活跃未指名拒绝；`fallback_count`/`last_archive_ref` 保留。`init --force` 同理删除全部活跃 change 目录 |

**fast / explore 入口即建 change 目录（v3.0.0 起）**：

- `/specpowers-fast` 自包含——入口即建 `openspec/changes/<slug>/` + meta(mode=fast) + `checklist.md` 骨架（agent 填充 3-5 条验收清单），apply fast 门禁按 `meta.mode=fast` 判定
- `/specpowers-explore` 收口 `record-design-doc` 即建 change 目录 + meta 登记——v2.0.0「explore 不建 changes/ 目录」定位解除；三件套仍由 propose 一站式生成

**回退额度**：apply/fast 态重入 propose 消耗项目生命周期唯一 1 次额度，计次在 `.specpowers/runtime.json`。

### v2.0.0 破坏性变更须知（v1.x 用户必读）

v2.0.0 完成阶段重命名与流程缩减（六阶段 → 五阶段），**旧命令名已移除**（一刀切，无别名）：

| v1.x 命令 | v2.0.0 命令 | 变化 |
|-----------|------------|------|
| `/specpowers-constitution` | `/specpowers-init` | 仅改名（产物仍为 `.specpowers/constitution.md`） |
| `/specpowers-brainstorm` | `/specpowers-explore` | 收口产物改为探索设计文档（`docs/specpowers/design/`），不再直接写 proposal.md |
| `/specpowers-specify` + `/specpowers-plan` | `/specpowers-propose` | **两阶段合并**：一次生成 proposal.md + spec.md + tasks.md 三件套，产物路径不变 |
| `/specpowers-build` | `/specpowers-apply` | 仅改名 |

- facade 子命令同步重命名（`init` / `explore` / `propose` / `apply`），旧子命令已删除
- 旧项目 **`state.json` 自动惰性迁移**（旧阶段名读出即归一，无需 reset，可从断点继续）
- 产物落盘路径与 v1.x 完全一致（`openspec/changes/<feature>/` 三件套 + `.specpowers/` 固定产物）

### 插件市场方式（ZCode / Claude Code / WorkBuddy）

```bash
# 1. 刷新市场源（重新拉取 GitHub 上的最新插件内容）
/plugin marketplace update specpowers-marketplace

# 2. 重装插件
/plugin install specpowers
```

> 若 install 提示"已安装"而未更新，先卸载再装：`/plugin uninstall specpowers` → `/plugin install specpowers`。

Codex CLI 对应（升级市场源后，在插件面板重新安装/刷新 specpowers）：

```bash
codex plugin marketplace upgrade specpowers-marketplace
```

### pip 方式（Cursor / Copilot / Windsurf 等）

```bash
pip install --upgrade git+https://github.com/john-weiwei/SpecPowers.git@v3.1.2

# 验证
specpowers --version
# → SpecPowers CLI v3.1.2

# 已用 pip 初始化过的项目建议重装刷新技能与 AGENTS.md 引导段（v3.1.1 Claude Code 插件清单兼容性修复；v3.1.0 读写 token 降耗，apply 读取按执行模式分流）
cd my-project
specpowers init --force
```

### 版本变更记录

| 版本 | 变更内容 |
|------|---------|
| v3.1.2 | **Windows hooks 死循环修复（UserPromptSubmit/SessionStart 60s 超时阻断）**：根因两处叠加——① 宿主经 `run-hook.cmd` → cmd.exe 一跳会把 `$PWD` 写成 Windows 风格（`E:/x/...`），hook 内「向上找 .git」循环以 `$PWD` 为起点，GNU dirname 对盘根 `"E:"` 返回自身永不收敛到 `/`；② 工作区非 git 仓库时循环无 `.git` 命中提前退出 → 空转直至宿主 60s 超时阻断。修复两者都做：hooks.json 改 **bash 直调**脚本（`bash "${CLAUDE_PLUGIN_ROOT}/hooks/<script>"`，绕开 .cmd → cmd.exe 一跳，顺带消除 cmd 解析 UTF-8 中文注释的 stderr 乱码），`session-sticky`/`check-deps` 上溯循环改 `probe_dir="$(pwd -P)"`（恒 POSIX 风格）+ dirname 收敛保护（`dirname` 不动即 break，异常路径兜底）；孤儿 `run-hook.cmd` 删除，检测逻辑与注入语义无变化；测试新增 Windows 死循环防回潮断言（pwd -P 起点/旧 `$PWD` 起点禁回潮/收敛保护/hooks.json bash 直调/包装器不得复活），用例数 433→434 |
| v3.1.1 | **Claude Code 插件清单兼容性修复**：宿主清单 `.claude-plugin/plugin.json` 删除 `hooks` 字段（`hooks/hooks.json` 是默认自动发现的标准路径，manifest 再声明一次加载时报 Duplicate hooks file detected）、`skills` 路径补 `./` 前缀（Claude Code 严格校验要求路径以 `./` 开头，缺前缀直接拒绝安装）——仅影响 Claude Code 插件分发，pip 安装与 ZCode/Codex/WorkBuddy 端无感；测试新增 Claude 宿主清单严格校验防回潮断言，用例数 432→433 |
| v3.1.0 | **读写 token 降耗（读侧只读必要内容 + 写侧只写必要内容 + 确定性层输出封顶）**：① apply 读取按「谁执行」分流——subagent 模式主会话只派发与校验，tasks.md 骨架读取（任务号/勾选/依赖/并行/检查点/修改范围，骨架失配回退全文），执行明细由新增确定性脚本 `scripts/task_brief.py` 直出 brief（切 `### Task N` 整段 + 顶部注释块，`--spec` 从 delta spec 确定性抽取场景原文附 brief 末尾，场景未命中降级提示不阻断，禁手工转写）；conductor/TDD/worktree 主会话亲自执行仍全文读（v2.11 质量硬边界保留）；② tasks.md「场景引用」瘦身为 Scenario 名列表（顿号分隔，禁抄 WHEN-THEN 原文——conductor 有 spec 全文兜底，subagent 由脚本附原文），写侧省任务数 × 场景长度的重复输出；③ proposal 迭代轮骨架两级读取 + Edit 化（与 spec/tasks 同构：Grep `^## \|^### 字段：`，字段卡片按需 Edit 替换/追加，字段未变不重输出数据流契约，迭代历史表 Edit 追加行，骨架失配降级全文）；④ explore 设计文档一次成型——数据流字段卡片与 capability frontmatter 引擎步骤 3 当场写全，收口从「覆盖写入同一文件」改 Edit 增量补正（决策摘要段替换/字段卡片追加，全文重写仅文档缺失损坏时），探索结论对话要点式（方案对比表 + 裁决项 + 路径，详细设计以落盘文档为准）；⑤ baseline.json 退出认知层必读——explore/apply 不再读全文，契约只留纪律声明（不新建顶层目录/不加新依赖类型），越界防护由 gate 确定性比对承担（脚本自行读 baseline.json 不占上下文）；⑥ archive constitution 证据核查改 Grep 段标题不读全文、合体后校验不读 baseline.json；⑦ 确定性层输出封顶：gate signals/out_of_scope/declared 超 20 条截断附 total 与 report 句柄、archive 未覆盖场景封顶 20 条 + 计数、resume-probe 活跃 >5 截断 + 后台汇总行（复用 sticky 截断模式）、status/auto-status/reconcile indent=2 → 紧凑单行 JSON；⑧ auto 汇总报告 ≤60 行封顶（无内容段落压缩为一行「无+原因」，超出指向落盘明细）；⑨ 测试新增 test_task_brief.py 14 用例（切段边界/已作废排除/名列表解析/场景抽取命中与降级/端到端/缺任务指引/标准库约束）+ test_builtin_skills 新增 TOKEN_SLIM_V31_ANCHORS 锚点组与防回潮断言（旧「WHEN-THEN 原文摘录」模板与 explore 收口覆盖语义不得回潮），既有 ITERATION_TOKEN_SLIM_ANCHORS apply 侧断言同步为按模式分流表述，用例数同步 430 |
| v3.0.0 | **状态机退役：全量工件推导（state.json 删除 + iterate 删除 + reset 破坏性重定义）**：① `state.json` 退役——旧项目首次任意 facade 命令自动迁移（幂等）：features 有 change 目录的条目补齐 `.specpowers-meta.json`（design_doc/mode/execution_mode/last_touched/created_at），无目录孤儿条目丢弃并警告，fallback_count/last_archive_ref 迁 `.specpowers/runtime.json`，原文件改名 `state.json.bak` 留底（确认无误可人工删除），损坏留底 `state.json.corrupted-<时间戳>`；② 阶段/活跃/轮次/前台全部工件推导——活跃 = `openspec/changes/` 目录扫描，阶段 = `derive_stage` 工件形态判定（explore/propose/apply/fast），轮次 = design-round-N.md 与 tasks.md「## Round N」推导，前台 = meta `last_touched` 最大者；`facade status` 全推导（含 runtime 两键，无 schema 键）、`facade switch` = touch meta last_touched（写点从 state 迁 meta）、`facade reconcile` = 推导核对报告 + 旧 state 迁移兜底；③ `facade iterate` 删除——人工迭代轮 = 重入 `/specpowers-propose`（场景调整）或 `/specpowers-explore`（方案变更），由目录推导自动识别开轮，无需命令确认（spec 增量修订/tasks 分轮演进/design-round-N 简易设计文档语义不变；auto new-round 保留，仅落 auto_base.rounds）；④ `facade reset` 重定义为破坏性删除——删除 `openspec/changes/<slug>/` 整目录 + auto_base 分片（工件不保留，需留存走 archive），非 CI 必须 `--force` 确认、多活跃未指名拒绝、fallback_count/last_archive_ref 保留；`init --force` 同理删除全部活跃 change 目录；⑤ fast 自包含——`/specpowers-fast` 入口即建 change 目录 + meta(mode=fast) + checklist.md 骨架（agent 填充 3-5 条验收清单），apply fast 门禁按 meta.mode=fast；⑥ explore 收口建目录——`record-design-doc` 即建 change 目录 + meta 登记，v2.0.0「explore 不建 changes/ 目录」定位解除（三件套仍由 propose 一站式生成）；⑦ 回退额度——apply/fast 态重入 propose 消耗项目生命周期唯一 1 次额度，计次落 `.specpowers/runtime.json`；⑧ 契约同步（explore/fast 登记与自包含语义、SKILL.md 工件推导叙事、dispatcher 工件形态校验）+ 文档同步（README/GETTING-STARTED 升级须知、迁移三步表、iterate/reset 对照表），测试用例数同步 414 |
| v2.12.0 | **状态机推导化第一步：工件对账 + 自包含登记 + reconcile 重建（state.json 降级为可重建缓存）**：① 双真相治理——需求级事实状态（活跃性/迭代轮次/设计文档指针）以 `openspec/changes/` 工件为权威，新增 `state_derivation` 推导纯函数模块（轮次 = design-round-N 与 tasks Round 小节取大、指针 = change 目录 meta）；② 读后对账——`fs_state._load_raw` 内嵌对账钩子：apply/archive 态僵尸条目（change 目录被手动归档/删除）自动清理并警告（原行为静默残留至下游撞墙）、propose 态窗口保护（命令跃迁与三件套落盘窗口内仅警告不清理，多会话并行安全）、explore/ready 态豁免（目录合法缺席）；脏检查落盘（无漂移零写盘）、警告缓冲 `drain_reconcile_warnings` 供命令输出层透传；③ change 目录自包含——explore 收口 `record-design-doc` 同步落 `.specpowers-meta.json`（design_doc 相对路径 + created_at），解除 v2.0.0「explore 不建 changes/ 目录」定位（三件套仍归 propose），`active_changes` 活跃判定同步扩展 meta（仅 meta 的目录也算活跃）；④ `facade reconcile` 新子命令——从工件重建缺失条目（meta + 三件套形态推导 stage/轮次/指针，三件套齐 → propose、仅 meta → explore），输出对账报告 JSON（清理/重建/不可恢复三类），state 损坏/跨机接管从「reset 全丢指针链」变为「reconcile 无损重建」；⑤ v3.0 路线图（本次不实施）：dispatcher 校验依据切换工件形态、iterate/switch 退役、fallback_count 迁极简文件、reset 负事实重定义、删除 state.json（详见 docs/specpowers/design/2026-11-17-state-derivation-design.md）；⑥ 契约同步：explore.md 登记语义（旧定位表述防回潮）、SKILL.md 工件对账小节、propose/auto 推导值措辞；测试新增 state_derivation 14 用例 + 对账/豁免/窗口/reconcile/meta 用例与防回潮锚点（旧「不创建 changes/ 目录」表述不得回潮），受对账冲击的既有用例按真实不变量适配（propose+ 态构造补 change 目录），用例数同步 388 |
| v2.11.0 | **迭代轮 token 收敛（proposal 历史表格化封顶 + spec/tasks 骨架两级读取 + Edit 化修订）**：① proposal.md 迭代历史从「每轮追加 5-8 行 `### Round` 多行小节」（随轮次线性变长，读写两侧同步膨胀）改为**单行表格 + 封顶滚动**——每轮 1 行（轮次/日期/输入/变化点关键词 ≤30 字），明细 >5 行时最旧连续轮次聚合为 1 行（指向 design-round-1~M.md），表格恒 ≤7 行、proposal 全文规模不随轮次增长；每轮完整明细的事实源本就是 design-round-N.md（方案变更轮）与 spec 末尾轮次注释行、tasks 的 Round 小节与已作废留痕，迭代历史只是速览不承载明细；旧多行格式读到即自动收敛无需迁移；② spec.md/tasks.md 迭代轮读取与修订**骨架两级读取 + Edit 化**——第一级 Grep 模式串提取结构清单（spec：requirement 分组 + 场景名 + WHEN 首行，受 OpenSpec validator 硬约束；tasks：任务号 + 勾选状态 + 轮次/作废边界 + 修改范围声明 + 场景引用，受 task-brief 脚本切分硬约束——锚点不漂移是局部化的结构前提），第二级仅对命中项（待更新场景/作废判定任务）局部读详情，无变化项保留 = 不动；修订落点从「读全文 → 整份重写」改为 Edit 精准操作（spec：场景段替换/删段/追加；tasks：作废移段、新任务插入 Round 小节、范围声明行替换为并集）；骨架命中数与文件规模明显不符（格式异常/损坏）时回退全文读取整份重写（降级路径写进契约防静默漏读）；③ 边界裁定——proposal 迭代轮仍全文读（覆盖更新语义需要全文，且①落地后规模已 O(1) 封顶）；**apply 侧读取不局部化**（tasks 全文执行清单漏读代价不对称、delta spec 全量 Scenario 含历史轮回归验证是质量硬边界，apply.md 写明禁止裁剪）；④ 确定性层零改动（gate 修改范围并集/archive_auditor 场景覆盖/task-brief 切分/openspec archive 合并均为脚本文本解析，非 LLM 消费方）；auto-iteration.md 迭代轮编排措辞对齐（以 propose.md 迭代轮小节为准）；⑤ 测试新增防回潮断言（历史表格表头 + 封顶滚动 + 旧格式自动收敛 + 两条骨架 Grep 模式串 + Edit 化 + 降级路径 + apply 不局部化锚点；旧多行历史模板 `### Round <N>（<日期>）` 不得回潮），用例数同步 361 |
| v2.10.0 | **设计文档 token 瘦身（写侧模板 6 章→5 章 + 读侧局部读取）**：① 写侧去冗余——删除三个纯复述章节：「项目上下文」（复述 baseline.json/constitution.md 已有内容，下游自行读取事实源，改为「相关既有模式」≤6 行只写与本需求直接相关的复用点/代码位置）、「需求分析」（并入「决策摘要」）、「组件划分」（并入「架构」，各组件职责一句话）；**「方案对比」章节保留**（对比表 + 推荐理由，跨会话决策依据可追溯）；决策摘要定稿为三要素（目标/方案选择/边界与约束，替代方案否决理由由方案对比章节承载不再重复）；② 精简纪律三条——禁止复述事实源（技术栈清单/项目结构/项目原则）、方案对比表每格一句话级 + 不展开落选方案详细设计、禁止粘贴大段代码（接口只写签名，定位「文件路径 + 类.方法」不用裸行号）；③ 读侧对齐——propose 人工模式从「必然读取设计文档」（整份读）改为与 auto 模式路径一致的局部读取：Grep 定位「决策摘要 + 数据流」章节（含 capability frontmatter）局部读取，其余小节按需回查，禁止默认整份重读；④ 探索结论输出模板「项目上下文」小节改要点式（2-3 行相关代码位置，不复述技术栈/结构）；⑤ 安全边界不动——数据流字段卡片五标签格式（propose/apply 硬依赖）、确定性层零改动（record-design-doc 只查登记+存在性）、auto 八要素解析（全文检索非章节绑定）、迭代轮 design-round 增量文档；⑥ 测试新增防回潮断言（5 章模板锚点 + 精简纪律锚点 + 旧章节「## 项目上下文」「## 需求分析」「### 组件划分」不得回潮 + propose 局部读取锚点），用例数同步 359 |
| v2.9.0 | **维护技能合并：specpowers-reset + specpowers-baseline → specpowers-maintain（技能数 11→10、阶段技能 9→8）**：① 合并动机——两个维护类技能均为无独立 prompts 契约的确定性命令薄入口，合并减少技能列表常驻 token 与条目数；② specpowers-maintain 按用户意图分流，**用户零学习成本**（自然语言调用无需记忆参数）——三层判定：意图语义判断为主路径（放弃/卡死/锁残留 → reset；结构变更/基线过期 → baseline）→ args/触发语境含显式子动作词直接按词分流（快捷形态，模型照抄确定性层报错文案零推断）→ 意图不明必问不执行（reset 破坏性、baseline 覆盖性，均不可猜）；③ 确定性层零逻辑改动——`facade reset` / `facade baseline` 子命令、handler、路由表、多活跃 `--feature` 路由全部不动，仅 12 处报错/锚点文案改锚定新入口（lock 3 / fs_state 2 / dispatcher 2 / resume_probe 3 / baseline_scanner 2）；④ **行为变更**——`/specpowers-reset` 与 `/specpowers-baseline` 两个 slash 名移除，统一为 `/specpowers-maintain`（pip 老用户重装刷新 AGENTS.md 引导段）；⑤ 测试新增 maintain 防回潮锚点断言（两分支命令 + 三层分流 + 零学习成本表述 + 旧技能目录不得回潮），技能集合断言 11→10 适配（installer/builtin_skills），用例数同步 357 |
| v2.8.0 | **多活跃需求原生支持（state.json schema 2：features 映射 + 推导式前台）**：① 数据模型——需求级状态（stage/mode/execution_mode/iteration_count/design_doc）从仓库级单 feature 字段迁入 `state.json` 的 `features` 映射（每需求一份，多需求并存互不覆盖；借鉴 OpenSpec「目录即队列 + 状态推导」哲学但保留 SpecPowers 阶段状态机/迭代轮等真状态承载），前台 = `last_touched` 最大者**推导式不落盘**（与 `openspec list --sort recent` 同构，操作即前台，多会话并行无指针争抢写点），全局仅留 fallback_count/last_archive_ref；死字段 fallback_used 借迁移清除；schema 1（v2.7.0 及以前扁平顶层）读出即迁移（feature 非空迁入映射 + 顶层 auto_base.json 原子搬入分片，幂等）；② auto_base 按需求隔离——`.specpowers/auto_base/<slug>.json`（认知层第 0 步直接写盘不持锁，多需求并行必须物理隔离，是唯一按需求拆分的状态文件），auto 三分判定/迭代轮/澄清全链路 per-feature；③ slug 即身份——开新入口（explore/propose/fast）解析出的 slug 命中活跃映射 = 该需求续作请求（走 from_stage 转换校验，explore 重入自然拒绝并给续作指引），未命中 = 新需求（from ready）——不需要专门查重逻辑；④ 多活跃路由三层设计——单活跃命令缺省作用于前台（体验与旧版零差异）/ 多活跃 + 推进类命令（apply/archive/reset/iterate/auto 系列/record-*）未指名 → **拒绝并列出活跃需求与阶段**（模型带 --feature 重试，确定性层兜底防错需求）/ 只读命令（status/auto-status/sticky）多需求全输出；新增 `facade switch <slug>` 纯切前台（touch last_touched）；⑤ 归档按需求终结——features 映射移除该键 + 该需求 auto_base 清理，其余活跃需求不受影响、前台自动切到剩余 last_touched 最大者；`reset --feature <slug>` 按需求放弃（多活跃未指名拒绝防误清全部）；⑥ 粘滞多需求化——sticky_note/probe_resume 每活跃需求一行锚点（前台标注、前台排首行，≤3 全列 >3 前台+汇总行控 token），六级判定第 2 级「命中哪个需求就按哪个需求处理」、第 4 级新需求直接开工（旧需求自动转后台）、解除条件 per-feature；⑦ 归档按序条款（README 多活跃小节）——多需求改动同一 capability 时归档是短临界区按序执行，后归档方对齐主规格（openspec delta 合并按 requirement 逐条应用，不同 requirement 天然不冲突）；⑧ 兼容层关键设计——load_state 返回「全局 + 前台展开」扁平视图（旧结构超集）/ save_state 按视图 feature 拆回映射，上层 handler 与 mode_controller 零感知；修复实现期抓到的 `_load_raw` 浅拷贝跨目录状态串扰 bug（DEFAULT_GLOBAL_STATE.features 被写入污染）；⑨ 测试新增 26 用例（迁移 4 + 并存路由 7 + 归档/reset 5 + 粘滞/probe 4 + auto 分片 2 + facade status/record 3 + 多活跃拒绝含在路由内）并适配既有用例到新模型（fs_state 结构断言/execution_mode 活跃需求构造/auto_base 新路径/fast 重入语义/record_design_doc 活跃目标），用例数同步 356 |
| v2.7.0 | **迭代轮简易设计文档（省 token）+ 会话粘滞（软粘滞）**：① 迭代轮不再「覆盖重写基线设计文档 + 追加迭代历史 + 重新 record-design-doc」（每轮重读重写整份文档且逐轮膨胀，token 消耗大头），改为**基线设计文档冻结不动**（`state.design_doc` 永远指向首轮文档、迭代轮不再重新登记，propose 门禁天然满足），方案变更轮新落简易设计文档 `openspec/changes/<feature>/design-round-<N>.md`（N=iteration_count 路径确定性推导，固定四节：本轮输入/方案对比（仅当分叉）/详细设计变更点（仅变化项）/修改范围增量；随 change 归档整体进 archive/ 保留设计演进链）；② propose 迭代轮读取清单锁死（现有 proposal.md + 最新 design-round-<N>.md，基线仅按需局部查阅、禁止整份重读）——设计文档唯一下游消费者是 propose（apply 读三件套、review 读 git diff、archive 不读设计文档），读侧不增反降、写侧大幅节省且不随轮次膨胀；③ 三件套增量规则（proposal 覆盖+迭代历史/spec 增量修订/tasks 分轮演进）完全不动；CLI/确定性层零改动；④ 会话粘滞——对话加载过任一 specpowers 技能且需求未归档时，后续消息默认先做相关性判定（六级规则：流程指令→结构化锚点→语义重叠→明显新需求→都不中→拿不准一律按相关），相关走流程/无关照常回答+末尾一行活跃需求提醒/新需求提示先归档，解除条件=归档或 reset（对话结束宿主侧不可观测，如实以磁盘状态为界；判定零额外读取、每条消息独立判定、确定性层状态机仍是最终防线）；⑤ 逐轮锚点行注入——`facade sticky-note` 子命令 + `resume_probe.sticky_note`（feature/stage/Round + capability + 修改范围前缀，本地文件 IO 零 LLM token，缺工件降级简版，零活跃零输出）+ hooks.json 注册 UserPromptSubmit 调新脚本 `hooks/session-sticky`（复用 check-deps 项目根定位与 bin 包装范式，失败静默 exit 0）；WorkBuddy/pip 形态无 hook 机制，靠主技能 SKILL.md「会话粘滞」小节条款 + 5 个流水线薄入口粘滞行覆盖；⑥ 测试新增 17 用例（sticky_note 9 + sticky-note 子命令 3 + design-round/粘滞/hooks 防回潮锚点 5），用例数同步 328 |
| v2.6.0 | **任意 agent 工具通用接入（零枚举化）**：① 定位句去枚举化——7 个契约技能与主技能 SKILL.md 的插件根变量表述从封闭端清单改为「模式 + 举例」（`*_PLUGIN_ROOT` 形态，如 ZCode/Claude/WorkBuddy 等，新工具同理），新 agent 工具无需再改技能正文；② 安装器 `--skills-root <路径>` 参数——与 `--integration` 互斥，任意不在七种内置集成之列的工具一步接入（11 技能整目录落位 + AGENTS.md 引导段），零代码改动；③ AGENTS.md 引导段默认生成（幂等标记段 `<!-- specpowers:begin/end -->`，重装整段替换、段前段后用户内容保留）——AGENTS.md 是跨工具事实标准，对不读取 skills 目录的规则驱动型工具是模型发现入口的唯一途径，同时兑现文档长期宣称的"pip 生成 rules 文件"（修正 README/GETTING-STARTED/pyproject 共 11 处陈旧表述为"复制技能目录 + 写入 AGENTS.md 引导段"）；④ `facade locate` 自描述命令——输出 JSON 报告 CLI 包路径、候选 skills 目录（插件市场/源码树与 pip 两形态自动探测）、技能清单、探索契约存在性、bin 包装脚本路径，模型在任何工具里执行一次即完成自定位，不依赖宿主环境变量与项目状态；⑤ 支持平台表补「其他任意工具 `--skills-root`」行，测试新增通用接入 5 用例（--skills-root 安装/AGENTS.md 幂等含段后内容保留/互斥报错/locate 源码树报告/locate 免 root）与 `*_PLUGIN_ROOT` 模式锚点防回潮（防回潮成封闭端枚举）；⑥ `to_scenario` 死函数删除——openspec 适配器残留的该函数（无任何调用方/CLI 暴露/契约引用）docstring 自称「brief.md 为 explore 阶段产出」却全库无路径约定，曾诱导模型把 brief.md 写到目标项目根目录（explore 产出实际由设计文档承担，brief.md 从不是注册产物），测试新增防回潮用例，用例数同步 311 |
| v2.5.1 | **跨端契约遵从修复（WorkBuddy 上 explore 不展示方案/连环提问/不落盘设计文档的根因治理）**：① 契约文件定位修复——9 个阶段技能正文统一写明主技能目录真实位置（兄弟目录定位句 + 插件市场 `${PLUGIN_ROOT}` 四端变量含 WorkBuddy `${CODEBUDDY_PLUGIN_ROOT}` + pip 形态 `<skills_root>` 路径示例 + Glob 兜底搜索句），消除裸相对路径 `prompts/<stage>.md` 在不级联加载主技能上下文的宿主上的断链（此前仅 specpowers-init 写明位置）；② explore 硬性产出契约前置——`specpowers-explore` 新增「硬性产出契约（HARD DELIVERABLES）」节，契约文件不可读时四条底线仍成立（静默探索禁止逐个提问循环/方案统一维度对比表+唯一推荐必须展示在对话中/设计文档必须 Write 落盘 `docs/specpowers/design/`/落盘后必须 record-design-doc 登记），并修正正文第 3 步无限定鼓励提问的反向误导措辞（改为"仅不可逆决策在结论后一次性批量提问，默认不打断"）；③ 主技能 CLI fallback 补全——「执行方式」节补 pip 安装形态包装脚本路径（`<skills_root>\specpowers\bin\specpowers.bat`，如 WorkBuddy `.workbuddy\skills\specpowers\bin\`）与 WorkBuddy 变量条目，消除 pip 形态下 `python -m` 失败无 fallback 可循的断点；④ 确定性层增强——check-deps 环境变量兜底链补读 `CODEBUDDY_PLUGIN_ROOT`（为后续 WorkBuddy hooks 实测铺路），record-design-doc 登记 advisory 段头检查（缺「## 方案对比」/「## 详细设计」段头警告不阻断，给空壳文档留可追溯信号，不误伤项目自有设计文档约定）；⑤ **pip 安装器断链修复**——`specpowers init --integration <agent>` 的技能拷贝段仍指向 v2.4.0 已删除的 commands/ 目录（`commands_dir.exists()` 恒为 False 静默跳过），pip 形态下 9 个阶段技能从未被安装（WorkBuddy pip 用户没有任何阶段入口）——改为直接整目录拷贝 `skills/specpowers-*`（9 阶段技能 + 内置 review，与插件市场 11 技能集合一致），删除 commands 时代死代码（`_get_commands_dir`/`_with_skill_name`）；⑥ **bin 包装脚本 cp936 兼容修复**——`specpowers.bat` 的 UTF-8 中文注释在中文 Windows 默认代码页（cp936）下被 cmd 错误解码、命令拆分错乱导致整个脚本无法执行（WorkBuddy 上 CLI fallback 直接崩），全文件改 ASCII-only；⑦ 测试新增防回潮断言（9 技能主技能目录定位锚点 + 7 契约技能 Glob 兜底句 + explore 硬产出锚点）与 advisory 两用例，新建 tests/test_installer.py 安装器产物完整性测试（11 技能集合/定位链闭合/bat ASCII-only），README 补 WorkBuddy CLI 可达性排查指引，用例数同步 305 |
| v2.5.0 | **初始化前置自动补跑（新用户不 init 直接开工不再静默劣化）**：① 5 个流水线薄入口技能（explore/propose/apply/archive/fast）Outline 统一加第 0 步「Init check first」——`.specpowers/constitution.md` 与 `baseline.json` 任一缺失 = 未初始化，告知用户后自动加载 `prompts/init.md` 完整执行 specpowers-init，再带着原输入继续目标技能（auto 编排本就内置 init、baseline/reset/init 为维护或初始化动作不适用）；② 确定性层兜底——dispatcher route 入口新增 `_check_initialized`（位于 transition 校验与锁之前）：未初始化时五阶段命令直接拒绝并给出「Run /specpowers-init first」可执行指引，替代原含糊的 "Valid from stages: ready" 报错（`_handle_fast` 内部 baseline 硬门禁因被统一覆盖而移除）；③ 契约措辞同步——explore.md「stage=init 时提示先跑 init」与 fast_mode.md「缺则拒绝」升级为自动补跑语义，主技能 SKILL.md「执行方式」新增「初始化前置」全局规则；④ 测试新增 route 层未初始化三用例（五阶段拦截给指引 / init·baseline·reset 放行 / 已初始化项目正常进入 transition 校验）与薄入口第 0 步防回潮断言，README/GETTING-STARTED 快速开始补「忘了先 init」说明，用例数同步 298 |
| v2.4.0 | **命令转技能：四端入口统一 + 探索引擎并入 explore 契约**（slash 调用名零破坏，`prompts/` 分层契约与确定性层逻辑零改动）：① 9 条阶段命令全部转为阶段技能（`skills/specpowers-<stage>/`，共 11 个技能），ZCode/Claude/CodeBuddy 三端清单删 `commands` 键，Codex 端从「无命令入口」变为 9 个显式技能直调（四端统一）；技能 description 统一精简为动词开头 ≤25 词（技能列表常驻系统提示的必修课），模型可经 Skill 工具自主调度阶段（auto 编排、resume 探测提示后直接续跑），并按描述语义反向建议入口（说「小改动」建议 fast、说「卡了」建议 reset）；② 探索引擎细则（四步流程/必须做禁止做规则表/方案对比·设计文档·探索结论三模板）内联并入 `prompts/explore.md` 第一步（HARD-GATE 措辞改为「必须完整执行」），删除引擎独立技能目录——11 个技能全部为用户可用入口，无内部单元以技能身份暴露，token 不增反降（省去技能包装开销约 30 行）；③ `prompts/auto.md` 编排第 3 步改为「经 explore 契约（含探索引擎细则）执行」；④ 测试新增阶段技能完整性断言（frontmatter name=目录名/契约引用不断链/无 $ARGUMENTS·handoffs·allowed-tools 残留/description 动词开头）与防回潮断言（commands/ 目录不存在、三端清单无 commands 键、skills/ 目录集合恰 11 个无 -engine 残留、explore.md 引擎细则锚点防误删、插件本体与用户文档无「内置 specpowers-explore 技能」残留表述），README 快速开始强化四入口引导（新用户只需理解一个决策点），README/GETTING-STARTED 用例数同步 294 |
| v2.3.1 | **token 消耗优化（契约分层按需加载，流程与产物零变更）**：① `prompts/auto.md`（30KB→14KB）拆出四份按需加载细则 `prompts/refs/`（迭代轮编排 `auto-iteration.md` / review 编排与归档收口 `auto-review.md` / 完整裁决规则表 `auto-adjudication.md` / explore 停靠 `auto-explore-halt.md`），fresh 主路径只载主契约，主契约保留精简裁决原则与按需加载索引；② review 审查规则唯一来源 `references/review-guidelines.md`（15.6KB→10KB）同样分层——Pass 4 跨文件数据流细则 `dataflow-tracking.md` 命中触发条件才加载、单方法调用链穿透细则 `method-review.md` 仅单方法模式加载、Codex 英文溯源移 `codex-origin.md` 不进执行上下文，review SKILL.md 同步引用；③ 主 SKILL.md（11KB→6KB）瘦身为路由层（合并「三个概念/三个开关」入命令参考、契约文件表一句话化）；④ auto 路径下 propose 优先消费 `auto_base.json` 八要素 `parsed` 字段，不全文重读设计文档（数据流章节仍按需回查）；⑤ 文档新增「省 token 建议」（人工模式推荐阶段间开新会话 + prompt 缓存提示）；⑥ 新增契约分层资源完整性测试（refs/ 与 review references/ 细则防误删 + 主契约引用防断链），README/GETTING-STARTED 用例数同步 286 |
| v2.3.0 | 门禁与续跑双增强（借鉴 Comet 的任务级路径门禁与 resume-probe 机制，落地为本仓库确定性实现）：① apply 结构门禁新增**修改范围比对**——propose 在 tasks.md 顶部注释块声明「修改范围：」路径前缀，gate 输出附 scope 比对结果，越界文件转人工（迭代轮取各轮声明并集，声明缺失 undeclared 兼容旧产物，流水线工件豁免）；② **活跃需求探测（ambient resume）**——SessionStart hook 顺带只读探测未完成流水线 / auto 断点 / 未归档 change，首条回复提示续跑命令，零活跃零噪音（bridge 新增只读子命令 resume-probe，探测绝不写状态、异常静默降级）；③ 修复 bin/specpowers 对 Windows 商店 python3 stub 的误判（command -v 命中假解释器导致包装脚本恒败，改用最小指令验证）；gate 命令新增 git_util.diff_name_only（core.quotepath=off 保中文路径）；④ **archive 场景覆盖核查**（规范即验收标尺）——归档前确定性校验 delta spec 每个 `#### Scenario:` 至少被一个任务的「场景引用」覆盖（新增 archive_auditor.scenario_coverage，宽松匹配防误报，fast 无场景自动跳过，提示不阻断不打回）；⑤ **gate 判定报告落盘**（借鉴 RTK recall 句柄）——有结构信号或越界改动时完整判定 JSON 落盘 `.specpowers/reports/`，输出附 report 句柄路径，人机按路径回查明细；⑥ constitution 模板新增可选「实现倾向」段（借鉴 Ponytail 七层决策阶梯，防过度工程原则可判定化）；⑦ explore/review 契约新增检索工具优先提示（项目已装 codegraph 类检索 MCP 时优先使用，避免盲目 grep） |
| v2.2.2 | 质量加固：Windows 中文编码链路（stdout/子进程显式 UTF-8）、结构门禁 src_patterns 深度对齐 + rename 折叠路径解析、init 幂等语义、锁释放竞态加固 + ctypes 句柄声明、run-hook.cmd 退出码透传 + superpowers 探测路径修正、清单 description 漂移修齐 + 11 项一致性断言、补 LICENSE、init 集成矩阵移除 cline/Aider、测试提速（git 仓库模板化）+ 假测试清理 |
| v2.2.1 | Codex 端图标补全：portable 根清单 interface 补 `logo` 与 `brandColor`（#4F46E5），`.codex-plugin/` 回退清单补齐同构 interface 六字段 |
| v2.2.0 | Codex 宿主清单注册 SessionStart hooks（依赖自动检测 ZCode / Claude Code / Codex 三端生效，Codex 需信任审核）；SKILL.md 修正 PLUGIN_ROOT 变量名 |
| v2.1.0 | 新增内置 `specpowers-review` 代码审查技能（git 上下文收集三模式 / 多 Pass 审查 / P0-P3 分级），auto 模式 review 切换内置引用 |
| v2.0.1 | 去除 specpowers-explore 技能「源 auto-brainstorm」溯源描述 |
| v2.0.0 | **破坏性变更**：六阶段收敛为五阶段（init → explore → propose → apply → archive），旧命令名移除，详见上方须知 |
| v1.3.0 | auto 模式新增需求澄清步骤（五维检查 + 推进深度上限 + 停靠 explore 产出未收敛草案） |
| v1.2.0 | auto 模式多轮迭代：未归档重入即同需求迭代轮（三分判定 + feature 锁定 + 归档收口） |
| v1.1.2 | 安全与健壮性修复 |
| v1.1.1 | specpowers-auto 命令可通过插件更新分发 |
| v1.1.0 | 命令文件统一加 specpowers- 前缀防撞名 |
| v1.0.1 | README 补充升级命令 |
| v1.0.0 | SpecPowers 多平台插件化首发 |

---

## 许可

MIT

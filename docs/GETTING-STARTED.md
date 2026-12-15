# SpecPowers 完整指南(Getting Started)

> 本文档是 SpecPowers 的**完整使用指南**(由原 README 全文迁移而来),涵盖安装、前置依赖、流水线详解、四条路径对比、apply 阶段详解、架构、项目结构与团队协作。
> 日常速览(安装 + 核心入口 + 升级)请看仓库根 [README.md](../README.md)。

> 桥接编排插件 — 在 OpenSpec + superpowers 之上叠加**结构一致性门禁**与**实时卡转人工**。

[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Version](https://img.shields.io/badge/version-3.1.2-blue)]()

SpecPowers 是一个通用 AI 编码 agent 插件。它不重写任何框架引擎，只编排 OpenSpec、superpowers 两套框架的原生能力，补上它们都没有的两条硬约束：

- **结构一致性门禁** — AI 写代码不能"无中生有"建目录/加依赖
- **实时卡转人工** — 遇到不确定性立刻暂停等人工判定，不静默跳过

---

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

## 升级

已安装旧版本的用户，按安装方式选择升级命令：

### v3.1.2 修复须知（Windows hooks 死循环）

v3.1.2 非破坏性（无需迁移）：修复 Windows 宿主经 `.cmd` 包装调用 hook 时 `$PWD` 被写成 Windows 风格（`E:/x/...`）、hook 内「向上找 .git」循环对盘根永不收敛，工作区非 git 仓库时空转直至宿主 60s 超时阻断 UserPromptSubmit/SessionStart 的问题（SpecPowers 2.4.0 起均受影响）。修复后 hooks.json 以 bash 直调脚本（绕开 .cmd → cmd.exe 一跳）+ 上溯循环 `pwd -P` 起点与 dirname 收敛保护；检测逻辑与注入语义无变化。老版本用户若遇每次发消息报 `Hook timed out after 60000ms`，升级本版即愈。

### v3.1.1 修复须知（Claude Code 插件清单兼容性）

v3.1.1 非破坏性（无需迁移）：仅修复宿主清单 `.claude-plugin/plugin.json` 在 Claude Code 下的两个安装阻断问题——`skills` 路径缺 `./` 前缀被严格校验拒绝安装、`hooks` 字段重复声明标准路径报 Duplicate hooks file detected。pip 安装与 ZCode/Codex/WorkBuddy 端行为无任何变化；Claude Code 插件用户更新市场清单后重装即可。

### v3.1.0 行为变更须知（读写 token 降耗）

v3.1.0 非破坏性（无需迁移），但认知层读写行为有四处变化，升级后无需任何手动步骤：

| 变化点 | v3.0.x 行为 | v3.1.0 行为 |
|--------|------------|------------|
| apply 读取 | 所有执行方式主会话全文读 tasks.md | 按「谁执行」分流：conductor/TDD/worktree 仍全文读；subagent 主会话骨架读取，任务 brief 由 `scripts/task_brief.py` 直出（含从 delta spec 确定性附上的场景原文） |
| tasks.md 场景引用 | 每任务抄录 Scenario 的 WHEN-THEN 原文 | 只写 Scenario 名列表（顿号分隔）——conductor 有 spec 全文兜底，subagent 由脚本附原文 |
| proposal 迭代轮 | 全文读 + 覆盖整写 | 骨架两级读取 + Edit 化（字段未变的迭代轮不再重输出数据流契约） |
| baseline.json | explore/apply 必读全文 | 认知层不再读——越界防护由 gate 确定性比对承担，契约只留纪律声明 |

确定性层输出同步封顶：gate/archive 列表超 20 条截断附计数（明细走落盘 report 句柄）、resume-probe 活跃 >5 截断汇总、status/auto-status/reconcile 紧凑单行 JSON、auto 汇总报告 ≤60 行。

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

# 已用 pip 初始化过的项目建议重装刷新技能与 AGENTS.md 引导段（技能清单已更新——v3.0.0 状态机推导化，reset 语义重定义）
cd my-project
specpowers init --force
```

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

> **忘了先 init？没关系（v2.5.0 起）**：直接调用 `/specpowers-explore` / `/specpowers-propose` / `/specpowers-fast` / `/specpowers-apply` / `/specpowers-archive` 时，技能会先检查 `.specpowers/constitution.md` 与 `.specpowers/baseline.json`——任一缺失即告知你并自动执行上面的初始化流程，完成后带着原输入继续目标阶段；确定性层在命令入口同步兜底，未初始化不会静默劣化。显式 `/specpowers-init` 仍是最推荐的开局方式。

> pip 方式用户需先在项目里跑安装器命令 `specpowers init`（见上方"安装 → 方式二"，复制技能目录并写入 AGENTS.md 引导段）；插件市场用户装好插件即可直接用 `/specpowers-init`。

### 2. 启动特性开发

| 场景 | 入口 |
|------|------|
| 需要探索 | `/specpowers-explore "需求"` |
| 直接开写 | `/specpowers-propose "需求"` |
| 小改动 | `/specpowers-fast "需求"` |
| 已有定稿设计文档，全流程自动 | `/specpowers-auto "设计文档路径"` |

### 3. 收尾

```
/specpowers-archive
```

### 4. 归档前调整需求（多轮迭代）

**归档前，所有调整都视为同一个需求的新迭代轮**，记录进当前 change 目录的同一个 spec 文件；归档即宣告需求终结、开启全新需求：

- **人工模式**：直接重入 `/specpowers-propose "调整描述"`（场景/范围调整）或 `/specpowers-explore`（方案变更）——识别到未归档的活跃需求时会与你确认开启新迭代轮，feature 锁定不变，spec 增量修订、tasks 分轮演进（已完成任务保留、被调整作废的任务留痕）；方案变更轮 v2.7.0 起**不再改写基线设计文档**，改为在 change 目录新落 `design-round-<N>.md` 简易设计文档（只写本轮增量：输入/方案对比/详细设计变更点/修改范围增量，归档时随 change 整体归档）——省 token 关键：基线冻结不再逐轮重读重写整份文档，且设计文档的唯一下游消费者 propose 的迭代轮读取清单同步锁死（现有 proposal + 最新 design-round，基线仅按需局部查阅）
- **auto 模式**：重入 `/specpowers-auto`（新文档 / 原文档 / `--instruction "口头调整"`），自动三分判定全新（fresh）/ 续跑（resume）/ 迭代轮（iterate）

> 注意：想开**全新需求**但当前需求未归档时，请先 `/specpowers-archive` 归档或 `/specpowers-maintain reset` 重置（v3.0.0 起为破坏性删除——清除该需求 change 目录与 auto_base 分片，非 CI 须 `--force` 确认）——未归档的活跃需求会接管 auto 的新文档输入，将其判定为旧需求的迭代轮（需求身份由归档状态唯一决定）。

> **会话粘滞（v2.7.0）**：对话中用过 specpowers 技能且需求未归档时，后续消息默认先做相关性判定——相关消息走流程、无关消息照常回答+末尾一行活跃需求提醒、拿不准一律按相关；解除条件 = 归档或 reset。ZCode/Claude/Codex 由 UserPromptSubmit hook 逐轮注入锚点行（feature/stage/Round + capability + 修改范围，零活跃零注入），WorkBuddy/pip 形态靠技能正文条款。与「每阶段开新会话省 token」不冲突：粘滞是**对话内不跑偏**，跨阶段换会话建议不变。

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
| `/specpowers-propose "需求"` | explore（或 ready） | 一站式生成 OpenSpec change 三件套：从设计文档提炼 proposal.md（含「## 数据流契约」）→ OpenSpec 场景格式 spec.md → superpowers `writing-plans` 瘦身 tasks.md（声明执行方式推荐 + 修改范围声明：conductor / worktree / subagent / TDD）；未归档重入=同需求迭代轮（经确认开轮，spec 增量修订、tasks 分轮演进） | `openspec/changes/<feature>/proposal.md` + `specs/<capability>/spec.md` + `tasks.md` |
| `/specpowers-apply` | propose（或 ready+fast） | ① 提示用户选择执行方式（conductor/worktree/subagent/TDD）；② 结构门禁：结构基线比对（git diff vs baseline.json，三态判定）+ 修改范围比对（实际改动 vs tasks.md 声明，越界转人工）；③ 调用 superpowers 能力池执行编码 | 代码变更 |
| `/specpowers-archive` | apply | 三职责收尾：原则核查（constitution 合规）→ 产物标记 → 合体后校验（多分支合并时检查结构一致性）。full 与 fast 统一走 `openspec archive`（强依赖 openspec CLI），合并 delta 到主规格 + change 快照归档 | `openspec/specs/<capability>/spec.md`（主规格，fast 模式下 capability = feature）+ `openspec/changes/archive/`（快照） |
| `/specpowers-fast "需求"` | init | 优化模式入口：agent 判定需求是否为“小改动”（bugfix/单文件/纯配置/纯文案/纯重构），确认后跳过 explore/propose，直接编码 → apply → archive；v3.0.0 起自包含——入口即建 change 目录 + meta(mode=fast) | `openspec/changes/<feature>/checklist.md`（验收清单骨架 3-5 条，agent 填充）+ meta(mode=fast) |
| `/specpowers-auto "设计文档路径"` | ready（fresh 首轮；任意活跃状态可重入，三分判定 fresh/resume/iterate） | 无人值守模式入口：以设计文档为唯一权威输入，解析八要素（功能名/方案/调用链/必测场景/修改范围/编码约束/降级策略/硬性边界）后先做**需求澄清**（五维检查 → 推进深度上限：方案未定等缺陷不停摆，停靠 explore 产出未收敛草案待补结论），再依次驱动 init → explore → propose → apply → specpowers-review（内置审查技能），**任何轮次默认都不归档**（`--archive` 或手动 `/specpowers-archive` 显式收口，`--archive` 先过收口前置检查）；所有确认/门禁节点自动裁决并留痕，review 修复最多 2 轮，仅硬阻断才停；中断后重入即续跑；**归档前重入（新文档/原文档/口头指令）都是同一需求的新迭代轮**（feature 锁定、spec 增量修订、tasks 分轮演进），归档即新需求 | 汇总报告（澄清结论/产物清单/审查结论/编译测试/遗留风险） |
| `/specpowers-maintain` | — | 维护入口（按用户意图分流，自然语言调用无需参数）：重置流水线（v3.0.0 起为破坏性删除——清除目标需求 `openspec/changes/<slug>/` 目录 + auto_base 分片与 `.lock`，需留存走 archive，多活跃须 `--feature`，非 CI 必须 `--force` 确认，不丢 baseline）或刷新结构基线（重扫项目顶层目录/依赖/源码规律 → 覆盖 `baseline.json`） | reset 删除该需求 change 目录；基线刷新更新 `baseline.json` |

### 四条路径对比

| | 常规（full） | 跳过探索 | 无人值守（auto） | 优化（fast） |
|---|---|---|---|---|
| **入口** | `/specpowers-explore` | `/specpowers-propose` | `/specpowers-auto "设计文档路径"` | `/specpowers-fast` |
| **适用** | 新特性，需求待梳理 | 需求已清晰 | 已有定稿设计文档，全程无需人工介入 | bugfix、单文件、纯配置/文案/重构 |
| **阶段** | explore → propose → apply → archive | propose → apply → archive | init → … → apply → specpowers-review（`--archive` 显式归档） | 用户编码 → apply → archive |
| **产物** | 设计文档 + 三件套（proposal/spec/tasks） | 三件套（proposal/spec/tasks） | 全套产物 + 汇总报告 | 验收清单(delta spec) + 主规格合并 |
| **能力池** | 全部可用 | 全部可用 | 全部可用 | 仅 TDD（禁 worktree/subagent） |
| **回退** | — | — | 硬阻断停下后重入续跑；归档前重入=同需求迭代轮 | 可升级为完整流程（1 次） |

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

## 架构

```
┌──────────────────────────────────────┐
│  认知层 (10 skills + 7 prompts/)     │  ← agent 加载执行
│  主技能（路由层）+ 8 个阶段技能      │
│  init/explore/propose/apply/archive/ │
│  fast/auto/maintain（薄入口）        │
│  + review 审查技能                   │
├──────────────────────────────────────┤
│  确定性层 (Python, 仅 stdlib)        │  ← skill 通过 Bash 调用
│  facade → dispatcher                 │
│  ├─ modules/ (扫描/门禁/审计/推导)   │
│  ├─ adapters/ (OpenSpec)             │
│  └─ core/ (git/lock/fs_state)        │
└──────────────────────────────────────┘
```

- **认知层**：纯 Markdown 指令集——主技能（路由层 + prompts/ + templates/）、8 个阶段技能（薄入口：slash 名即技能名，加载主技能上下文后跟随 `prompts/<stage>.md` 契约）、review 审查技能（探索引擎细则内联于 explore 契约，不以技能形态暴露），作为 skill 插件被 agent 加载
- **确定性层**：Python 内部 helper，执行基线扫描、**工件推导**（v3.0.0 起活跃 = `openspec/changes/` 目录扫描、阶段 = `derive_stage` 工件形态判定、轮次 = design-round-N 与 tasks「## Round N」推导、前台 = meta `last_touched` 最大者——无状态机文件）、文件锁、git 操作等确定逻辑；本机过程量（fallback_count/last_archive_ref）落 `.specpowers/runtime.json`

---

## 项目结构

```
specpowers/
├── marketplace.json             ← 插件市场入口清单（ZCode）
├── .claude-plugin/marketplace.json    ← Claude Code 市场入口清单
├── .agents/plugins/marketplace.json   ← Codex / ChatGPT 市场入口清单
├── .codebuddy-plugin/marketplace.json ← WorkBuddy 市场入口清单
├── scripts/gen_icon.py          ← 插件图标生成脚本（输出 plugins/specpowers/assets/icon.png）
├── pyproject.toml               ← 包配置（pip 安装场景）
├── plugins/
│   └── specpowers/              ← 插件根（四平台共用）
│       ├── plugin.json          ← portable 根清单（agent-plugins.org 开放标准，Codex 首选）
│       ├── .zcode-plugin/plugin.json     ← ZCode 清单
│       ├── .claude-plugin/plugin.json    ← Claude Code 清单
│       ├── .codex-plugin/plugin.json     ← Codex 清单
│       ├── .codebuddy-plugin/plugin.json ← WorkBuddy 清单
│       ├── assets/icon.png      ← 插件图标（市场条目 icon URL / Codex composerIcon 共用）
│       ├── skills/              ← 10 个技能（v2.4.0 起 9 条阶段命令转为技能，v2.9.0 维护技能合并）
│       │   ├── specpowers/      ← 主编排 skill（路由层 + prompts/ + templates/）
│       │   │   ├── SKILL.md
│       │   │   ├── prompts/     ← 7 个阶段契约（init/explore/propose/apply/archive/fast_mode/auto）
│       │   │   │   └── refs/    ← auto 低频细则按需加载（迭代轮/review 编排/裁决表/explore 停靠，省 token）
│       │   │   └── templates/   ← constitution/auto 汇总/澄清报告模板
│       │   ├── specpowers-init|explore|propose|apply|archive|fast|auto|maintain/
│       │   │                    ← 8 个阶段技能（薄入口：加载主技能上下文 + 跟随 prompts/<stage>.md；
│       │   │                      探索引擎细则内联于 prompts/explore.md 第一步，不以技能形态暴露）
│       │   └── specpowers-review/   ← 内置代码审查技能（auto 模式 review 环节 + 独立审查）
│       │   ├── SKILL.md
│       │   ├── references/      ← 审查规则（主指南 + Pass 4/单方法两份细则按需加载 + Codex 溯源）
│       │   ├── scripts/gather_review_context.py ← git 上下文收集（三模式 + 方法体提取）
│       │   └── scripts/tests/         ← 审查脚本回归测试（unittest）
│       └── scripts/specpowers_cli/  ← 内嵌 Python bridge 包
│           ├── main.py          ← specpowers init 安装器
│           ├── bridge/          ← 确定性执行层
│           │   ├── facade.py
│           │   ├── dispatcher.py
│           │   ├── core/        ← git_util / lock / fs_state / platform / errors
│           │   ├── modules/     ← baseline_scanner / structure_gate / …
│           │   └── adapters/    ← openspec
│           └── bin/             ← shell 包装脚本（自动定位包）
├── tests/                       ← 测试套件（434 用例，含 skills/specpowers-review 内置回归 24 用例）
```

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

---

## 许可

MIT

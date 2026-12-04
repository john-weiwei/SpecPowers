"""清单一致性测试 —— 9 份清单 + 包版本 + pyproject 版本同步校验。

覆盖发布时需人工同步的全部版本源：
  - 4 份宿主 plugin.json（zcode / claude / codex / codebuddy）
  - 1 份 portable 根清单（plugins/specpowers/plugin.json，
    agent-plugins.org 开放标准，Codex 新格式首选；顶层 additionalProperties
    为 false，自定义字段只能下沉 extensions 命名空间）
  - 4 份市场 marketplace.json（仓库根 / .claude-plugin / .agents/plugins / .codebuddy-plugin）
  - specpowers_cli.__version__
  - pyproject.toml 的 project.version

版本策略（v2.2.0 起）：
  - .agents/plugins/marketplace.json（仅 Codex 读）不写 version，
    Codex 从插件内 plugin.json 读版本
  - .claude-plugin/marketplace.json 必须写 version：当前 ZCode 解析市场清单
    优先读 .claude-plugin/marketplace.json，且靠「条目 version vs 安装记录
    version」检测插件更新——条目缺 version 会导致更新永远检测不到
    （Claude 侧无碍：version 是其官方可选字段，且 Claude 总以 plugin.json 为准）
  - 旧市场清单（仓库根 / .codebuddy-plugin）保留 version，写了就必须与 plugin.json 一致

另锁定各市场/宿主规范必需字段：
  - Claude 市场：顶层必须带 owner，source 为 ./ 开头的相对路径（Claude 市场规范）
  - Codex 市场：插件条目必须带 policy.installation / policy.authentication / category，
    source.path 为 ./ 开头、相对市场根（Codex 市场规范）
  - WorkBuddy（codebuddy）首版清单策略：
    - 市场清单必须带 owner（WorkBuddy 市场规范必需字段）
    - plugin.json 不注册 hooks（hooks.json 使用 ${CLAUDE_PLUGIN_ROOT}，
      WorkBuddy 官方变量为 ${CODEBUDDY_PLUGIN_ROOT}，兼容性实测前不启用）
  - Codex 宿主清单注册 hooks（Codex 已支持插件 hooks，与 Claude 同一事件 schema，
    hook 命令收到兼容的 ${CLAUDE_PLUGIN_ROOT} 变量；需用户信任审核后运行）
  - Claude 宿主清单不注册 hooks、skills 必须以 ./ 开头（v3.1.1 实测：Claude Code
    严格校验要求 manifest 路径以 ./ 前缀开头，缺前缀直接拒绝安装；且 hooks/hooks.json
    是默认自动发现的标准路径，manifest 再声明一次会报 Duplicate hooks file detected）

图标策略（v2.2.0 起）：
  - ZCode 市场页图标读市场条目 icon（绝对 URL，官方市场同款做法）——
    ZCode 可见两份市场清单（仓库根 / .claude-plugin）条目必须带 icon 且一致，
    URL 用 jsDelivr CDN（GitHub raw 国内经常不可达，会退化成裂图）
  - Codex 市场条目白名单（name/source/policy/category）无 icon——Codex 端图标走
    plugin.json 的 interface 块（composerIcon/logo/brandColor，官方规范要求指向
    插件包内真实文件）；portable 根清单（extensions.com.openai.interface，新版
    Codex 首选）与 .codex-plugin/ 回退清单（顶层 interface，旧版 Codex）双份同步，
    两边图标字段必须一致
  - WorkBuddy 市场条目 icon 支持未实测，保守不写（实测后可放开）
  - 图标源文件 plugins/specpowers/assets/icon.png 由 scripts/gen_icon.py 生成，
    替换图标只需重跑脚本并推送（jsDelivr URL 随 @main 引用自动指向新文件）

作者：SpecPowers Team 2026-09-20（ZCode / GLM-5.3）
"""

import json
import re
from pathlib import Path

from specpowers_cli import __version__

REPO_ROOT = Path(__file__).resolve().parent.parent

# 4 份宿主清单（插件目录内）
PLUGIN_MANIFESTS = [
    "plugins/specpowers/.zcode-plugin/plugin.json",
    "plugins/specpowers/.claude-plugin/plugin.json",
    "plugins/specpowers/.codex-plugin/plugin.json",
    "plugins/specpowers/.codebuddy-plugin/plugin.json",
]

# 4 份市场清单（仓库级；各平台只识别自己约定路径）
MARKETPLACE_MANIFESTS = [
    "marketplace.json",
    ".claude-plugin/marketplace.json",
    ".agents/plugins/marketplace.json",
    ".codebuddy-plugin/marketplace.json",
]

# 不写 version 的市场清单（仅 Codex 读；Codex 从插件内 plugin.json 读版本）
VERSIONLESS_MARKETPLACE_MANIFESTS = [
    ".agents/plugins/marketplace.json",
]

# ZCode 解析市场清单优先读 .claude-plugin/marketplace.json（根 marketplace.json 为兜底），
# 且靠条目 version 检测更新——两份必须都带 version
ZCODE_VISIBLE_MARKETPLACE_MANIFESTS = [
    "marketplace.json",
    ".claude-plugin/marketplace.json",
]


# portable 根清单（agent-plugins.org 标准；Codex 检测到它后忽略 .codex-plugin/ 兼容回退）
PORTABLE_MANIFEST = "plugins/specpowers/plugin.json"

# 图标源文件（scripts/gen_icon.py 生成）与市场条目引用的 CDN URL
ICON_REL_PATH = "plugins/specpowers/assets/icon.png"
ICON_CDN_URL = (
    "https://cdn.jsdelivr.net/gh/john-weiwei/SpecPowers@main/"
    "plugins/specpowers/assets/icon.png"
)

# PNG 文件魔数（前 8 字节），用于校验图标确为 PNG 而非空文件或文本
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# portable 清单顶层允许的字段（schema 顶层 additionalProperties: false）
PORTABLE_ALLOWED_FIELDS = {
    "$schema",
    "name",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}


def _load_json(rel_path):
    """读取仓库内 JSON 文件并解析为 dict。"""
    return json.loads((REPO_ROOT / rel_path).read_text(encoding="utf-8"))


def _pyproject_version():
    """从 pyproject.toml 提取 project.version。"""
    content = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*"([^"]+)"', content, re.MULTILINE)
    assert match, "pyproject.toml 中未找到 version 字段"
    return match.group(1)


def test_all_manifests_exist():
    """9 份清单文件必须全部存在。"""
    for rel in PLUGIN_MANIFESTS + MARKETPLACE_MANIFESTS + [PORTABLE_MANIFEST]:
        assert (REPO_ROOT / rel).is_file(), f"清单缺失：{rel}"


def test_plugin_manifests_consistent():
    """4 份宿主 plugin.json + portable 根清单的 name/version 必须一致。"""
    pairs = [(rel, _load_json(rel)) for rel in PLUGIN_MANIFESTS + [PORTABLE_MANIFEST]]
    first_name = pairs[0][1]["name"]
    first_version = pairs[0][1]["version"]
    for rel, manifest in pairs:
        assert manifest["name"] == first_name, f"{rel} 的 name 与其他清单不一致"
        assert manifest["version"] == first_version, f"{rel} 的 version 与其他清单不一致"


def test_marketplace_manifests_consistent():
    """4 份市场清单的插件条目 name 必须与 plugin.json 一致；写了 version 则必须一致。"""
    plugin_manifest = _load_json(PLUGIN_MANIFESTS[0])
    for rel in MARKETPLACE_MANIFESTS:
        marketplace = _load_json(rel)
        entry = marketplace["plugins"][0]
        assert entry["name"] == plugin_manifest["name"], f"{rel} 插件名与 plugin.json 不一致"
        if "version" in entry:
            assert entry["version"] == plugin_manifest["version"], (
                f"{rel} 插件版本与 plugin.json 不一致"
            )


def test_versionless_marketplace_manifests():
    """版本策略：.agents/plugins（仅 Codex 读）不写 version，Codex 从 plugin.json 读。"""
    for rel in VERSIONLESS_MARKETPLACE_MANIFESTS:
        entry = _load_json(rel)["plugins"][0]
        assert "version" not in entry, (
            f"{rel} 不应写 version——Codex 从插件内 plugin.json 读版本"
        )


def test_zcode_visible_marketplaces_carry_version():
    """ZCode 更新检测依赖市场条目 version（.claude-plugin 优先、根清单兜底），缺失则更新永远检测不到。"""
    plugin_manifest = _load_json(PLUGIN_MANIFESTS[0])
    for rel in ZCODE_VISIBLE_MARKETPLACE_MANIFESTS:
        entry = _load_json(rel)["plugins"][0]
        assert entry.get("version") == plugin_manifest["version"], (
            f"{rel} 条目必须携带与 plugin.json 一致的 version——ZCode 靠它检测插件更新"
        )


def test_claude_marketplace_has_owner():
    """Claude 市场规范要求 marketplace.json 顶层必须带 owner 字段。"""
    marketplace = _load_json(".claude-plugin/marketplace.json")
    owner = marketplace.get("owner")
    assert isinstance(owner, dict) and owner.get("name"), (
        "Claude 市场清单缺少必需的 owner 字段（owner.name）"
    )


def test_claude_marketplace_source_relative():
    """Claude 市场规范：source 必须为 ./ 开头、相对市场根的相对路径。"""
    entry = _load_json(".claude-plugin/marketplace.json")["plugins"][0]
    source = entry["source"]
    assert isinstance(source, str) and source.startswith("./"), (
        "Claude 市场清单 source 必须是 ./ 开头的相对路径字符串"
    )
    assert ".." not in source, "Claude 市场清单 source 不允许包含 ../"


def test_codex_marketplace_policy():
    """Codex 市场规范：插件条目必带 policy.installation/policy.authentication/category。"""
    entry = _load_json(".agents/plugins/marketplace.json")["plugins"][0]
    policy = entry.get("policy", {})
    assert policy.get("installation") in {
        "AVAILABLE",
        "INSTALLED_BY_DEFAULT",
        "NOT_AVAILABLE",
    }, "Codex 市场清单缺少合法的 policy.installation"
    assert policy.get("authentication") in {"ON_INSTALL", "ON_FIRST_USE"}, (
        "Codex 市场清单缺少合法的 policy.authentication"
    )
    assert isinstance(entry.get("category"), str) and entry["category"], (
        "Codex 市场清单缺少必需的 category"
    )


def test_codex_marketplace_source_path():
    """Codex 市场规范：source.path 必须为 ./ 开头、相对市场根（而非 .agents/plugins/）。"""
    entry = _load_json(".agents/plugins/marketplace.json")["plugins"][0]
    source = entry["source"]
    assert isinstance(source, dict), "Codex 市场清单 source 应为对象（source/path）"
    path = source.get("path", "")
    assert path.startswith("./"), "Codex 市场清单 source.path 必须以 ./ 开头"
    assert ".." not in path, "Codex 市场清单 source.path 不允许逃出市场根"
    assert (REPO_ROOT / path).is_dir(), f"Codex 市场清单 source.path 指向的目录不存在：{path}"


def test_codebuddy_marketplace_has_owner():
    """WorkBuddy 市场规范要求 marketplace.json 必须带 owner 字段。"""
    marketplace = _load_json(".codebuddy-plugin/marketplace.json")
    assert "owner" in marketplace and marketplace["owner"], "WorkBuddy 市场清单缺少必需的 owner 字段"


def test_codebuddy_plugin_has_no_hooks():
    """WorkBuddy 首版策略：plugin.json 不注册 hooks（变量兼容性实测前不启用）。"""
    manifest = _load_json("plugins/specpowers/.codebuddy-plugin/plugin.json")
    assert "hooks" not in manifest, (
        "WorkBuddy 清单注册了 hooks——若 ${CLAUDE_PLUGIN_ROOT} 兼容性已实测通过，"
        "可移除本用例并补充 hooks 字段（./hooks/hooks.json）"
    )


def test_portable_manifest_schema_fields():
    """portable 清单顶层字段必须落在 schema 允许集合内（additionalProperties: false）。"""
    manifest = _load_json(PORTABLE_MANIFEST)
    assert manifest["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", (
        "portable 清单 $schema 必须指向 agent-plugins.org 1.0.0 官方 schema"
    )
    extra = set(manifest) - PORTABLE_ALLOWED_FIELDS
    assert not extra, f"portable 清单出现 schema 外顶层字段（会被拒载）：{sorted(extra)}"


def test_portable_manifest_openai_extension():
    """portable 清单的 OpenAI 扩展：interface 展示元数据 + requirements 依赖声明。"""
    extension = _load_json(PORTABLE_MANIFEST)["extensions"]["com.openai"]
    interface = extension.get("interface", {})
    assert interface.get("displayName"), "com.openai 扩展缺少 interface.displayName"
    assert interface.get("shortDescription"), "com.openai 扩展缺少 interface.shortDescription"
    assert interface.get("category"), "com.openai 扩展缺少 interface.category"
    assert "requirements" in extension, (
        "根清单含 inline extensions.com.openai 时 Codex 会整体忽略 .codex-plugin/ 回退，"
        "依赖声明必须随迁至扩展内"
    )


def test_codex_plugin_has_hooks():
    """Codex 已支持插件 hooks：宿主清单注册 ./hooks/hooks.json（信任审核后生效）。"""
    manifest = _load_json("plugins/specpowers/.codex-plugin/plugin.json")
    assert manifest.get("hooks") == "./hooks/hooks.json", (
        "Codex 清单应注册 hooks（./hooks/hooks.json）——Codex 兼容 ${CLAUDE_PLUGIN_ROOT}，"
        "未信任时自动跳过，注册无副作用"
    )


def test_claude_plugin_manifest_strict_paths():
    """Claude 宿主清单严格校验：skills 路径必须 ./ 开头，且不得注册 hooks（防回潮）。"""
    manifest = _load_json("plugins/specpowers/.claude-plugin/plugin.json")
    skills = manifest.get("skills")
    assert isinstance(skills, str) and skills.startswith("./"), (
        "Claude 清单 skills 路径必须以 ./ 开头——缺前缀会被 Claude Code 严格校验拒绝安装"
    )
    assert "hooks" not in manifest, (
        "Claude 清单不得注册 hooks——hooks/hooks.json 是默认自动发现的标准路径，"
        "manifest 再声明一次会在加载时报 Duplicate hooks file detected"
    )


def _assert_png(rel_path):
    """校验仓库内指定路径存在且为 PNG 文件（魔数校验）。"""
    path = REPO_ROOT / rel_path
    assert path.is_file(), f"图标文件缺失：{rel_path}"
    with path.open("rb") as fp:
        assert fp.read(len(PNG_MAGIC)) == PNG_MAGIC, f"图标不是合法 PNG 文件：{rel_path}"


def test_icon_asset_exists():
    """图标源文件必须存在且为 PNG（scripts/gen_icon.py 可重新生成）。"""
    _assert_png(ICON_REL_PATH)


def test_marketplace_icon_field():
    """ZCode 市场页图标读条目 icon：ZCode 可见两份市场清单必须带一致的 jsDelivr URL。"""
    for rel in ZCODE_VISIBLE_MARKETPLACE_MANIFESTS:
        entry = _load_json(rel)["plugins"][0]
        icon = entry.get("icon")
        assert icon == ICON_CDN_URL, (
            f"{rel} 条目 icon 必须为统一的 jsDelivr CDN URL——"
            f"ZCode 市场页靠该字段渲染插件图标，缺失或不一致会退化成默认灰块"
        )
    # URL 必须真实指向仓库内图标文件，且 URL 换成 GitHub raw 也能反解回同一文件
    assert ICON_REL_PATH in ICON_CDN_URL, "icon URL 必须能反解回仓库内图标路径"
    _assert_png(ICON_REL_PATH)


def test_portable_manifest_composer_icon():
    """Codex 端图标走 plugin.json 的 interface：composerIcon/logo 必须指向包内真实 PNG，brandColor 为合法 hex。"""
    interface = _load_json(PORTABLE_MANIFEST)["extensions"]["com.openai"]["interface"]
    assert interface.get("composerIcon") == "./assets/icon.png", (
        "portable 清单 extensions.com.openai.interface 缺少 composerIcon——"
        "Codex 市场条目无 icon 字段，图标只能经插件清单声明"
    )
    assert interface.get("logo") == "./assets/icon.png", (
        "portable 清单 interface.logo 应与 composerIcon 复用同一图标文件"
    )
    brand = interface.get("brandColor", "")
    assert re.fullmatch(r"#[0-9a-fA-F]{6}", brand), (
        f"portable 清单 interface.brandColor 必须为 #RRGGBB 格式，当前为：{brand}"
    )
    _assert_png(ICON_REL_PATH)


def test_codex_plugin_interface_block():
    """Codex 双清单同步：.codex-plugin/ 回退清单顶层 interface 的图标字段必须与 portable 扩展内一致。"""
    fallback = _load_json("plugins/specpowers/.codex-plugin/plugin.json").get("interface", {})
    portable = _load_json(PORTABLE_MANIFEST)["extensions"]["com.openai"]["interface"]
    for field in ("composerIcon", "logo", "brandColor"):
        assert fallback.get(field) == portable.get(field), (
            f"`.codex-plugin/plugin.json` 的 interface.{field} 与 portable 清单不一致——"
            "旧版 Codex 读回退清单，缺图标字段会导致市场无图标"
        )


def test_codex_and_codebuddy_marketplace_no_entry_icon():
    """策略锁定：Codex 市场条目白名单无 icon；WorkBuddy 未实测保守不写。"""
    entry = _load_json(".agents/plugins/marketplace.json")["plugins"][0]
    assert "icon" not in entry, (
        "Codex 市场条目白名单（name/source/policy/category）不含 icon——"
        "图标应写在 plugin.json 的 interface.composerIcon"
    )
    codebuddy_entry = _load_json(".codebuddy-plugin/marketplace.json")["plugins"][0]
    assert "icon" not in codebuddy_entry, (
        "WorkBuddy 市场条目 icon 支持未实测，首版保守不写"
        "（实测支持后可移除本断言并补 icon 字段）"
    )


def test_package_version_matches_manifests():
    """包版本号（__version__ / pyproject）必须与清单 version 一致。"""
    plugin_manifest = _load_json(PLUGIN_MANIFESTS[0])
    expected = plugin_manifest["version"]
    assert __version__ == expected, "specpowers_cli.__version__ 与 plugin.json version 不一致"
    assert _pyproject_version() == expected, "pyproject.toml version 与 plugin.json version 不一致"


# ---- 血肉层一致性（v2.2.2 起）：description/keywords/requirements/文档版本 tag ----
# 骨架字段（name/version/icon）之上，文案类字段同样会被各端展示或误导用户，
# 本组断言把「改一处漏一处」的历史漂移（portable description 曾落后一个版本）锁死。


def test_plugin_manifests_description_consistent():
    """5 份 plugin.json（4 宿主 + portable）的 description 必须逐字一致。

    回归：portable 根清单 description 曾与 4 份宿主漂移一个版本
    （缺 explore/review 内置技能说明），且无任何测试报错。
    """
    descriptions = {rel: _load_json(rel)["description"] for rel in PLUGIN_MANIFESTS + [PORTABLE_MANIFEST]}
    first_rel, first_desc = next(iter(descriptions.items()))
    for rel, desc in descriptions.items():
        assert desc == first_desc, f"{rel} 的 description 与 {first_rel} 不一致（漂移）"


def test_requirements_declared_consistent():
    """5 份清单的依赖声明（commands/plugins，剔除各端有意差异的 _detect 文案）必须一致。

    portable 的依赖在 extensions.com.openai.requirements 内，宿主清单在顶层
    requirements——结构不同但内容必须同源。
    """
    portable = _load_json(PORTABLE_MANIFEST)["extensions"]["com.openai"]["requirements"]
    first_rel = PLUGIN_MANIFESTS[0]
    first = _load_json(first_rel)["requirements"]
    for key in ("commands", "plugins"):
        assert portable[key] == first[key], (
            f"portable 清单 requirements.{key} 与 {first_rel} 不一致"
        )
    for rel in PLUGIN_MANIFESTS[1:]:
        req = _load_json(rel)["requirements"]
        for key in ("commands", "plugins"):
            assert req[key] == first[key], f"{rel} 的 requirements.{key} 与 {first_rel} 不一致"
    # superpowers 必须标注 optional: true——与市场文案「可选推荐」、README「推荐」同源
    plugins = {p["name"]: p for p in first["plugins"]}
    assert plugins.get("superpowers", {}).get("optional") is True, (
        "superpowers 依赖声明必须 optional: true（缺失时 propose/apply 降级为提示词引导）"
    )


def test_marketplace_entry_description_consistent():
    """写了 description 的市场清单条目必须互相一致，且不得宣称 superpowers「必需」。"""
    descriptions = {}
    for rel in MARKETPLACE_MANIFESTS:
        entry = _load_json(rel)["plugins"][0]
        if "description" in entry:
            descriptions[rel] = entry["description"]
    assert descriptions, "没有任何市场清单条目带 description"
    first_rel, first_desc = next(iter(descriptions.items()))
    for rel, desc in descriptions.items():
        assert desc == first_desc, f"{rel} 条目 description 与 {first_rel} 不一致"
        assert "必需）" not in desc.split("superpowers")[-1], (
            f"{rel} 条目不得宣称 superpowers 必需——requirements 已标注 optional: true"
        )


def test_keywords_consistent():
    """写了 keywords 的清单（5 份 plugin.json + 3 份市场条目）关键词必须一致。"""
    all_keywords = {}
    for rel in PLUGIN_MANIFESTS + [PORTABLE_MANIFEST] + MARKETPLACE_MANIFESTS:
        entry = _load_json(rel)
        entry = entry["plugins"][0] if "plugins" in entry else entry
        if "keywords" in entry:
            all_keywords[rel] = entry["keywords"]
    assert all_keywords, "没有任何清单带 keywords"
    first_rel, first_kw = next(iter(all_keywords.items()))
    for rel, kw in all_keywords.items():
        assert kw == first_kw, f"{rel} 的 keywords 与 {first_rel} 不一致"


def test_docs_pinned_install_tag_matches_version():
    """README/GETTING-STARTED 的 pip 安装命令 pin @vX.Y.Z tag——升版漏改用户会永远装旧版。"""
    version = _load_json(PLUGIN_MANIFESTS[0])["version"]
    for doc in ("README.md", "docs/GETTING-STARTED.md"):
        content = (REPO_ROOT / doc).read_text(encoding="utf-8")
        tags = re.findall(r"SpecPowers\.git@(v[\d.]+)", content)
        assert tags, f"{doc} 未找到 pip 安装 tag"
        for tag in tags:
            assert tag == f"v{version}", f"{doc} 安装 tag {tag} 与清单 version v{version} 不一致"
        badges = re.findall(r"badge/version-([\d.]+)-blue", content)
        for badge in badges:
            assert badge == version, f"{doc} 版本徽章 {badge} 与清单 version {version} 不一致"


def test_skill_md_version_matches():
    """skills/specpowers/SKILL.md frontmatter 的 version 必须与清单 version 一致。"""
    content = (REPO_ROOT / "plugins/specpowers/skills/specpowers/SKILL.md").read_text(encoding="utf-8")
    match = re.search(r"^version:\s*([\d.]+)\s*$", content, re.MULTILINE)
    assert match, "SKILL.md frontmatter 缺少 version 字段"
    assert match.group(1) == _load_json(PLUGIN_MANIFESTS[0])["version"], (
        "SKILL.md version 与 plugin.json version 不一致"
    )


def test_documented_case_count_matches():
    """README/GETTING-STARTED 宣称的测试用例数必须与实际用例数一致（防文档漂移）。"""
    actual = sum(
        1
        for base in ("tests", "plugins/specpowers/skills/specpowers-review/scripts/tests")
        for p in (REPO_ROOT / base).rglob("test_*.py")
        for line in p.read_text(encoding="utf-8").splitlines()
        if re.match(r"\s*def test_\w+\(", line)
    )
    for doc in ("README.md", "docs/GETTING-STARTED.md"):
        content = (REPO_ROOT / doc).read_text(encoding="utf-8")
        match = re.search(r"(\d+)\s*(?:个测试用例|用例)", content)
        assert match, f"{doc} 未找到「N 个测试用例/N 用例」声明"
        assert int(match.group(1)) == actual, (
            f"{doc} 宣称 {match.group(1)} 用例，实际 {actual}——测试增减后须同步文档"
        )

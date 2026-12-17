<p align="center">
  <img src="assets/hero-banner.svg" alt="Monte Carlo Transport — AI 持续演进，物理规律永恒" width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-111827.svg?style=for-the-badge" alt="License: Apache-2.0" /></a>
  <a href="SKILL.md"><img src="https://img.shields.io/badge/Standard-agentskills.io-0F766E.svg?style=for-the-badge" alt="AgentSkills Standard" /></a>
  <img src="https://img.shields.io/badge/Status-Active_Development-2563EB.svg?style=for-the-badge" alt="开发迭代中" />
  <img src="https://img.shields.io/badge/Engines-13_Indexed-0284C7.svg?style=for-the-badge" alt="覆盖 13 款主流引擎" />
  <img src="https://img.shields.io/badge/Catalog-33_Verified_Tools-059669.svg?style=for-the-badge" alt="33 项实测核验工具" />
  <img src="https://img.shields.io/badge/Dependencies-Zero_(Python_Stdlib)-7C3AED.svg?style=for-the-badge" alt="零外部依赖" />
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

<p align="center">
  <a href="#为什么值得收藏与现有单引擎项目有何不同">核心差异</a> ·
  <a href="#架构与穿越模型演进的六阶段工作流">系统架构</a> ·
  <a href="#实机验证与审计展示">验证展示</a> ·
  <a href="#主流生态收录一览">生态矩阵</a> ·
  <a href="#30-秒快速上手">快速上手</a> ·
  <a href="#高校教学与课题组采用">高校采用</a> ·
  <a href="#演进路线图">路线图</a> ·
  <a href="#引用方式">引用</a>
</p>

---

**Monte Carlo Transport（蒙特卡洛粒子输运）** 是一套面向科研人员、高校课题组与全网 AI Agent 的独立开源、跨引擎 **Agent Skill**（兼容 `agentskills.io` 标准）、**垂类权威生态导航**与**零依赖科学验证中心**，统一覆盖 **MCNP、PHITS、OpenMC、Geant4、OpenGATE (GATE 10)、OpenTOPAS、FLUKA、Serpent、SCALE、EGSnrc、PENELOPE、RMC 与 SuperMC/TopMC**。

> **核心理念：AI 持续演进，物理规律永恒（AI evolves. Physics remains.）。** 无论未来大模型变得多强，还是在端侧使用轻量小模型，**本机基线锁定、2D/3D 几何切片检查、核数据库溯源、统计收敛体检与跨机可复现校验**永远不会过时。

---

## 为什么值得收藏（与现有单引擎项目有何不同？）

目前 GitHub 上的蒙卡工具与 AI Skill 几乎全是**按单个程序割裂的**（`MontePy` / `PyMCNP` 只管 MCNP，`PHITS-Tools` 只管 PHITS，`AREX-Skill` 只管 OpenMC，`FUSION` 只管 Geant4，`AutoFLUKA` 只管 FLUKA，`serpentTools` 只管 Serpent）。

而无论高校教学还是科研工程，用 AI 做蒙卡模拟最危险的始终是同一种静默失效：**程序返回退出码 `0`、曲线图看着很漂亮，但物理结果是错的**（密度正负号填反、栅元 `cell` 与曲面 `surface` 引用断裂、表面穿越流与体积通量混同、2D/3D 几何重叠未查、统计尾未收敛，或误用了含已知物理 Bug 的引擎版本）。

| 对比维度 | 无约束纯 Prompt 盲写 | 单引擎封装 / 专用 Skill | **Monte Carlo Transport (Morois)** |
|---|:---:|:---:|:---:|
| 跨引擎覆盖（`13` 款主流程序） | 容易串语法、编造卡片 | 仅限单一程序 | **统一覆盖 `13` 款引擎与核数据工具链** |
| 离线权威工具导航（`33` 项实查） | 依赖过时训练记忆 | 范围受限 | **带检索基准日（`2026-12-17`）的可信导航** |
| 大小模型分级路由（端侧 vs 前沿） | 一刀切 | 写死流程 | **Stage 0 双轨自适应路由** |
| 本机基线盘点与工况预检 | 经常跳过直接重写 | 极少强制 | **强制 Stage 1 & 2（`mc_audit.py`）** |
| 零依赖静态输入卡与计分审计 | 无 | 依赖重型运行环境 | **纯 Python 标准库快通道校验** |
| 2D/3D 几何 + `z`-score + Run Manifest | 全靠人工 | 零散 | **端到端六阶段可复现门禁闭环** |
| 高校教学与双语开箱即用 | 无 | 仅英文 | **完整中英双语教学与课题组指南** |

---

## 架构与穿越模型演进的六阶段工作流

<p align="center">
  <img src="assets/workflow-architecture.svg" alt="模型自适应路由与六阶段物理验证流水线架构图" width="100%" />
</p>

### 三大核心支柱

1. **Stage 0 · 大小模型自适应入口路由（兼顾端侧小模型与前沿超级大模型）**
   - **端侧 / 轻量 / 本地小模型**：把离线可读的 `references/ecosystem-catalog.json` 当作高信噪比垂类中转站（即使没有联网搜索能力，也能准确查到 `PHITS 3.371+ AI`、`FUSION`、`PyMCNP`、`AREX-Skill`、`AutoFLUKA 2.0` 等权威官方工具），并把确定性拓扑与语法体检卸载给零依赖脚本 `scripts/mc_audit.py`。
   - **前沿通用超级大模型**：**绝不束缚其建模创造力**，自由发挥复杂 CSG/CAD 构型、减方差与自动化脚本能力，仅守住永不过时的物理真实性验证门禁。
2. **穿越时代的六阶段标准工作流（[简体中文](references/standard-workflow.zh-CN.md) · [English](references/standard-workflow.md)）**
   - **阶段 1（`discover`）**：写任何新卡片前，先只读盘点用户本机已有基线资产（已有材料卡、栅元/曲面定义、CAD 模型、核数据库与历史基线）。
   - **阶段 2（`preflight`）**：先与研究者明确锁定工况、网格密度、能量/步长分箱、归一化口径与目标统计误差。
   - **阶段 3–6**：强制输出 2D/3D 几何切片、试算 FOM 定标、跨机/多种子 `$z$`-score 统计一致性检验，以及带误差棒出图与 SHA-256 Run Manifest 溯源交付。
3. **零依赖快通道审计器与正反例单测体系**
   - `scripts/mc_audit.py` 仅依赖 **Python 3.9+ 标准库**（零第三方包），配套 **23 项单元测试**，涵盖合成正确输入卡、坏拓扑、错密度符号、缺失预检项及公开仓库脱敏自检。

---

## 实机验证与审计展示

仓库中的每一项验证声明都有可直接运行的基准代码支撑，而不是停留在口头规范。

<p align="center">
  <img src="assets/benchmark-verification-preview.svg" alt="Monte Carlo Transport 1D 比尔-朗伯解析对照与跨机 z-score 校验预览图" width="960" />
</p>

### 零依赖静态审计实测样例（`mc_audit.py`）

运行 `python scripts/mc_audit.py input --engine mcnp examples/synthetic_mcnp_sphere.inp`，可在毫秒级完成栅元/曲面/材料拓扑校验，并显式标明每条计分卡的物理语义（杜绝把 `F1` 表面穿越流误当成 `F2`/`F4` 通量）：

```json
{
  "status": "PASS",
  "errors": [],
  "warnings": [],
  "info": {
    "engine": "mcnp",
    "cells": [1, 2, 3],
    "surfaces": [1, 2],
    "materials": [1],
    "tallies": ["f1:n", "f2:n", "f4:n"],
    "partial_parse": false,
    "tally_semantics": {
      "f1:n": "surface-current (particles crossing surface, NOT flux)",
      "f2:n": "surface-flux (particles/cm^2)",
      "f4:n": "cell-track-length-flux (particles/cm^2)"
    }
  }
}
```

---

## 主流生态收录一览

> **时效声明（检索基准日：`2026-12-17`）**：[`references/ecosystem-catalog.json`](references/ecosystem-catalog.json) 中的全部 33 条工具/Skill 记录均标注了 `last_checked` 核验日期、上游地址、开源协议与成熟度分级（`official` / `mature` / `candidate` / `alpha`）。若上游厂商后续发布更新版本，按此基准日定向刷新即可，不隐瞒时间边界。

| 引擎 / 领域 | 已收录主流开源工具链 | 已收录 AI Skill / 基准 |
|---|---|---|
| **MCNP** (LANL) | `MontePy` (INL, MIT)、`mcnptools` (LANL, BSD-3)、`PyMCNP` (`BSD-3-Clause-LBNL`) | `PyMCNP` 原生 `SKILL.md`、`mcnp-skills`（待审候选） |
| **PHITS** (JAEA) | `PHITS-Tools` (MPL-2.0, JOSS) | JAEA 官方 AI 工作流（`3.37+`，`3.371` GEM 修复）、`PHITSBench`、`phits-ai-editor`（alpha） |
| **OpenMC / CAD 与核数据** | `openmc`、`DAGMC`、`cad_to_dagmc`、`CAD_to_OpenMC`、`GEOUNED` (EUPL-1.2)、`McCad` (LGPL-2.1)、`neutronics_material_maker`、`NJOY21`、`ENDFtk`、`SANDY` | `AREX-Skill`（`openmc`） |
| **Geant4 / 医学物理** | `Geant4`、`OpenGATE` (GATE 10 纯 Python)、`OpenTOPAS` (MIT)、`pyg4ometry` (GPL-3.0)、`EGSnrc` (AGPL-3.0)、`PENELOPE` / `penEasy` | `FUSION` (MIT Geant4 Skill)、`GRACE`、`geant4_claude`、`geant4-mcp` |
| **FLUKA** (CERN/INFN) | `Flair`、`pyg4ometry` | `AutoFLUKA 2.0`（`fluka_skills/SKILL.md`） |
| **Serpent / SCALE / 高校常用程序** | `serpentTools` (MIT)、`SCALE/MAVRIC/KENO` (ORNL)、`RMC` (清华)、`SuperMC/TopMC` | 跨引擎审查清单、Run Manifest 与跨机 `z`-score 检验 |

---

## 30 秒快速上手

### 1. 作为标准 Agent Skill 加载（`agentskills.io`）

将仓库克隆到任意兼容 `agentskills.io` 的 AI 编程助手（Codex、Claude Code、Antigravity、Cursor、Gemini CLI 等）技能目录中即可自动发现 [`SKILL.md`](SKILL.md)：

```bash
git clone https://github.com/Moroiser/monte-carlo-transport.git
```

### 2. 本地零依赖自检、审计与基准复现

```bash
# 1. 全量自检：SKILL.md 规范、站内链接、生态目录结构与脱敏检查
python scripts/mc_audit.py self-check

# 2. 按引擎或领域离线查询权威工具/Skill 目录
python scripts/mc_audit.py catalog --engine mcnp
python scripts/mc_audit.py catalog --category medical-physics

# 3. 建模前只读盘点当前工作区已有基线文件
python scripts/mc_audit.py discover .

# 4. 审计合成 MCNP / PHITS 输入卡、阶段 2 工况预检与阶段 6 Run Manifest
python scripts/mc_audit.py input --engine mcnp examples/synthetic_mcnp_sphere.inp
python scripts/mc_audit.py input --engine phits examples/synthetic_phits_slab.inp
python scripts/mc_audit.py preflight assets/preflight-spec.example.json
python scripts/mc_audit.py manifest assets/run-manifest.example.json

# 5. 运行零依赖 1D 比尔-朗伯解析基准并重新渲染验证图
python examples/beer_lambert_benchmark.py
python examples/render_verification_figure.py

# 6. 检查 OpenMC 运行环境与核数据就绪度（诚实返回 PASS 或 BLOCKED）
python scripts/mc_audit.py openmc-env

# 7. 运行全部 23 项正例与对抗反例单元测试
python -m unittest discover -s tests -v
```

---

## 高校教学与课题组采用

本项目特别为**核工程、辐射防护与医学物理方向高校老师、研究生及课题组**准备了开箱即用的双语规范：

- **双语采用手册**：[高校教学与课题组采用指南（简体中文）](references/academic-lab-guide.zh-CN.md) · [Academic & Research Group Guide (English)](references/academic-lab-guide.md)
- **核心工程参考**：
  - [六阶段标准工作流](references/standard-workflow.zh-CN.md) / [Standard Workflow (EN)](references/standard-workflow.md)
  - [跨引擎语法陷阱与版本通告清单](references/engine-checklists.md)
  - [几何切片、统计十检、FOM 与跨机 z-score 规范](references/verification-and-visualization.md)
  - [OpenMC 平板输运门禁模板](examples/openmc_slab_benchmark.py)

<details>
<summary><strong>展开查看仓库目录结构</strong></summary>

```text
monte-carlo-transport/
├── SKILL.md                               # agentskills.io 标准技能入口
├── README.md / README.zh-CN.md            # 中英双语旗舰门面文档
├── CHANGELOG.md                           # 迭代变更日志
├── LICENSE                                # Apache-2.0 开源协议
├── assets/
│   ├── hero-banner.svg                    # 仓库顶部主视觉 Banner
│   ├── workflow-architecture.svg          # Stage 0 路由与六阶段验证架构图
│   ├── benchmark-verification-preview.svg # 1D 比尔-朗伯解析对照与跨机 z-score 预览图
│   ├── preflight-spec.example.json        # 阶段 2 工况锁定清单模板
│   └── run-manifest.example.json          # 阶段 6 可复现溯源清单模板
├── scripts/
│   └── mc_audit.py                        # 零依赖 CLI：self-check / catalog / discover / input / preflight / manifest / openmc-env
├── references/
│   ├── ecosystem-catalog.json             # 33 项实查工具与 Skill 目录（基准日 2026-12-17）
│   ├── ecosystem-wayfinder.md             # 大小模型路由与垂类工具导航说明
│   ├── standard-workflow.zh-CN.md / .md   # 六阶段物理验证标准工作流
│   ├── engine-checklists.md               # 跨引擎语法、计分语义与已知 Bug 通告
│   ├── verification-and-visualization.md  # 2D/3D 几何审查、统计十检与跨机检验方法
│   └── academic-lab-guide.zh-CN.md / .md  # 高校教学与课题组落地手册
├── examples/
│   ├── beer_lambert_benchmark.py          # 零依赖 1D 蒙卡解析与双流验证基准
│   ├── render_verification_figure.py      # 可复现 SVG 验证图生成脚本
│   ├── openmc_slab_benchmark.py           # OpenMC 环境门禁模板
│   ├── synthetic_mcnp_sphere.inp          # 纯合成 MCNP 球壳测试卡
│   ├── synthetic_phits_slab.inp           # 纯合成 PHITS 平板测试卡
│   └── ci.github-workflow.yml             # 可直接启用的 GitHub Actions CI 模板
└── tests/
    └── test_mc_audit.py                   # 23 项正例与对抗反例单元测试
```

</details>

---

## 演进路线图

当前仓库在 `main` 分支持续打磨，待多轮实质迭代成熟后再正式发布首个里程碑 Release：

- [x] `agentskills.io` 标准跨引擎 Skill 架构与 Stage 0 大小模型自适应路由
- [x] 13 款主流蒙卡引擎、33 项实查权威工具/Skill 离线目录（`2026-12-17` 基准）
- [x] 零依赖 `mc_audit.py` 快通道审计器（`discover` / `input` / `preflight` / `manifest` / `self-check`）
- [x] 1D 比尔-朗伯解析对照基准、SVG 验证图与 23 项单元测试
- [ ] 扩展 OpenMC Python API、Geant4 宏文件（`.mac`）与 FLUKA 卡片静态审计器
- [ ] 接入 OpenMC / Geant4 容器化实机验证基准矩阵
- [ ] 增补屏蔽、临界与医学物理剂量学纯合成公开验证算例
- [ ] 吸收多轮高校与工程反馈后，正式发布首个精选里程碑 Release

---

## 引用方式

如果你在课程教学、课题组研究或 AI 辅助粒子输运流程中使用了本项目，欢迎按以下 BibTeX 引用：

```bibtex
@software{morois_monte_carlo_transport,
  title   = {Monte Carlo Transport: Cross-Engine Agent Skill and Scientific Verification Hub},
  author  = {Morois Open Science},
  year    = {2026},
  url     = {https://github.com/Moroiser/monte-carlo-transport},
  license = {Apache-2.0}
}
```

## 开源许可与合规声明

- **Skill、文档与审计脚本**：采用 **Apache-2.0** 协议开源（详见 [LICENSE](LICENSE)）。
- **零受控程序或敏感数据**：本仓库**不包含**任何 `MCNP`、`PHITS`、`FLUKA`、`Serpent` 的可执行程序、官方手册、核数据库或非公开设施数据。用户须通过各程序官方授权渠道获取仿真引擎与截面库。

---

<p align="center">
  由 <a href="https://github.com/Moroiser"><strong>Morois</strong></a> 严谨构建 · <em>AI 持续演进，物理规律永恒。</em>
</p>

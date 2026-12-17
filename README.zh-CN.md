# Monte Carlo Transport（蒙特卡洛粒子输运）

> **AI evolves. Physics remains.**（AI 持续演进，物理规律永恒。）

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-111827.svg)](LICENSE)
[![Release](https://img.shields.io/badge/Release-v0.1.0-2563EB.svg)](CHANGELOG.md)
[![Agent Skills](https://img.shields.io/badge/Standard-agentskills.io-0F766E.svg)](SKILL.md)

[English](README.md) · **简体中文**

<p align="center">
  <img src="assets/benchmark-verification-preview.svg" alt="Monte Carlo Transport 1D 比尔-朗伯解析对照与跨机 z-score 校验预览图" width="940" />
</p>

一套面向人类科研人员、高校课题组与全网 AI Agent 的独立开源、跨引擎 **Agent Skill**（兼容 `agentskills.io` 标准），统一覆盖 **MCNP、PHITS、OpenMC、Geant4、OpenGATE (GATE 10)、OpenTOPAS、FLUKA、Serpent、EGSnrc** 的生态导航、科学审核与可复现验收。

## 为什么值得收藏（与现有单引擎项目有何不同？）

目前 GitHub 上的蒙卡工具和 AI Skill 几乎全是**按单个程序割裂的**（`MontePy`/`PyMCNP`/`mcnptools` 只管 MCNP，`PHITS-Tools` 只管 PHITS，`AREX-Skill`/`CAD_to_OpenMC` 只管 OpenMC，`FUSION`/`geant4-mcp` 只管 Geant4，`AutoFLUKA` 只管 FLUKA，`serpentTools` 只管 Serpent）。

而无论高校教学还是科研攻关，用 AI 做蒙卡模拟最怕的始终是同一件事：**程序退出码为 `0`、图表看着很漂亮，但物理结果是错的**（密度正负号错、栅元 `cell` 与曲面 `surface` 引用断裂、通量与穿越流混同、统计尾未收敛、2D/3D 几何未核查、或误用了含已知物理 Bug 的引擎版本）。

`monte-carlo-transport` 不造轮子、不绑死平台，只解决三件最核心的事：

1. **垂类全生态 33 项实查权威工具/Skill 离线导航（检索基准日明确标注：`2026-12-17`）**：专注蒙特卡洛粒子输运及紧邻的 CAD/CSG 几何转换（`DAGMC`、`GEOUNED`、`McCad`、`pyg4ometry`）、核数据与灵敏度工具链（`NJOY21`、`ENDFtk`、`SANDY`、`neutronics_material_maker`）、AI Skill/基准（`PHITS 3.371+ AI`、`FUSION`、`PyMCNP`、`AREX-Skill`、`AutoFLUKA 2.0`、`PHITSBench`、`GRACE`）与医学物理框架，覆盖 13 大主流/高校常用程序。全部外链与 GitHub 许可证均已实机核验并标注 `last_checked`。
2. **穿越模型演进的六阶段标准工作流（[简体中文](references/standard-workflow.zh-CN.md) · [English](references/standard-workflow.md)）**：强制**先盘点用户本机现成基线资产**（`mc_audit.py discover`：已有材料卡、栅元/曲面、CAD、核数据），并**先与用户核实工况、网格密度、步长与误差目标**（`mc_audit.py preflight`），再经由 2D/3D 几何切片、试算 FOM 定标、跨机 $z$-score 统计一致性检验与标准化带误差棒出图完成闭环交付。
3. **面向高校老师与课题组的开箱即用规范**：提供中英双语 [高校教学与课题组采用指南](references/academic-lab-guide.zh-CN.md)（[English](references/academic-lab-guide.md)）、零依赖可运行 [1D 比尔-朗伯解析与双流跨机验证基准](examples/beer_lambert_benchmark.py) 与 [OpenMC 门禁模板](examples/openmc_slab_benchmark.py)。

## 主流生态收录一览

| 引擎 / 领域 | 已收录主流开源工具链 | 已收录 AI Skill / 工作流 |
|---|---|---|
| **MCNP** (LANL) | `MontePy` (INL, MIT)、`mcnptools` (LANL, BSD-3)、`PyMCNP` (`BSD-3-Clause-LBNL`) | `PyMCNP` 原生 `SKILL.md`、`mcnp-skills`（待审候选） |
| **PHITS** (JAEA) | `PHITS-Tools` (MPL-2.0, JOSS) | JAEA 官方 AI 工作流（`3.37+`，`3.371` GEM 修复）、`phits-ai-editor`（alpha） |
| **OpenMC / CAD 与核数据** | `openmc`、`DAGMC`、`cad_to_dagmc`、`CAD_to_OpenMC`、`GEOUNED` (EUPL-1.2)、`McCad` (LGPL-2.1)、`neutronics_material_maker`、`NJOY21` / `ENDFtk` | `AREX-Skill`（`openmc`） |
| **Geant4 / 医学物理** | `Geant4`、`OpenGATE` (GATE 10 纯 Python)、`OpenTOPAS` (MIT)、`pyg4ometry` (GPL-3.0)、`EGSnrc` (AGPL-3.0)、`PENELOPE` / `penEasy` | `FUSION` (MIT Geant4 Skill)、`geant4_claude`、`geant4-mcp` |
| **FLUKA** (CERN/INFN) | `Flair`、`pyg4ometry` | `AutoFLUKA 2.0`（`fluka_skills/SKILL.md`） |
| **Serpent / SCALE / 高校常用程序** | `serpentTools` (MIT)、`SCALE/MAVRIC/KENO` (ORNL)、`RMC` (清华)、`SuperMC/TopMC` | 跨引擎审查清单、Run Manifest 与跨机 $z$-score 检验 |

## 快速自检（零外部依赖）

```bash
python scripts/mc_audit.py self-check
python scripts/mc_audit.py input --engine mcnp examples/synthetic_mcnp_sphere.inp
python scripts/mc_audit.py input --engine phits examples/synthetic_phits_slab.inp
python scripts/mc_audit.py preflight assets/preflight-spec.example.json
python scripts/mc_audit.py manifest assets/run-manifest.example.json
python examples/beer_lambert_benchmark.py
python examples/render_verification_figure.py
python -m unittest discover -s tests -v
```

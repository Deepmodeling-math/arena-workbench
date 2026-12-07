# GitHub 合并与发布操作手册（方案 A）

所有本地分支与提交均已就绪并逐仓通过原仓 `scripts/verify_pr.py --mode static --base-ref origin/main` 与 `pr-guard.yml` 同款受保护路径检查。**尚未执行任何 `git push`**，确认后按以下顺序推送即可。

---

## 一、独立中枢仓：`Deepmodeling-math/arena-workbench`

1. 在 GitHub 组织 `https://github.com/organizations/Deepmodeling-math/repositories/new` 创建空私有仓库 **`arena-workbench`**（不要勾选 README / .gitignore）。
2. 本地推送：
```bash
cd "/Users/newtides/Library/Mobile Documents/com~apple~CloudDocs/DP数学攻关赛/arena-workbench"
git push -u origin main
```

---

## 二、三个赛道仓轻量 PR（100% 绿灯 CI，零触碰受保护路径）

每个仓库都在最新 `origin/main`（含 `Subproblems.lean` P1 注册表）之上切出了分支 `feat/v2-obstruction-blueprint-playground`，**仅新增 `docs/` 与 `client/arena_client.py`**，绝不修改 `Spec.lean`、`Subproblems.lean`、`Suggested.lean`、`<Pkg>.lean`、`roadmap.json`、`scripts/` 或 `.github/`。

### 1. `Deepmodeling-math/t0-ekr`
```bash
cd "/Users/newtides/Library/Mobile Documents/com~apple~CloudDocs/DP数学攻关赛/t0-ekr"
git push -u origin feat/v2-obstruction-blueprint-playground
```
- **PR 标题**：`docs(arena): add Phase 0 obstruction map, v2 blueprint & 70-80 student Playground kit`
- **PR 摘要**：
  - 新增 `docs/obstruction-map.json`（Phase 0 机器验证反例：`OBS-T0-01` `(6,3,2)` 10 元半二十面体相交族、`OBS-T0-02` `(7,3,2)` 星族平均度屏障、`OBS-T0-03` Hilton–Milner 非平凡族）与假设空间 MAP-Elites 坐标网格；
  - 新增 `docs/blueprint-v2.json`（T0 两级 AND-OR 归约拆解与 L1–L4 并发任务槽位，配合 `T0EKR/Subproblems.lean` 审题提案流程）；
  - 新增 `docs/PLAYGROUND_SKILL.md`、`docs/STUDENT_QUICKSTART.md`、`docs/t0-open-in-agent-prompt.md`（修复 Playground「用智能体打开」默认论文画图模板）及零依赖单文件客户端 `client/arena_client.py`；
  - 已本地通过 `python3 scripts/verify_pr.py --mode static --base-ref origin/main` 与 `pr-guard.yml` 受保护路径检查，零触碰冻结文件。

### 2. `Deepmodeling-math/t1-goldbach`
```bash
cd "/Users/newtides/Library/Mobile Documents/com~apple~CloudDocs/DP数学攻关赛/t1-goldbach"
git push -u origin feat/v2-obstruction-blueprint-playground
```
- **PR 标题**：`docs(arena): add Phase 0 obstruction map, 10-shard M3 blueprint & Playground client kit`
- **PR 摘要**：
  - 新增 `docs/obstruction-map.json`（`OBS-T1-01` `[4,1000]` 499 偶数最小见证统计与 `n=2` 边界、`OBS-T1-02` Selberg 奇偶性障碍）；
  - 新增 `docs/blueprint-v2.json`（`M3` 10 区间零冲突分片、`M4` 陈氏定理两级归约树、`M5` 圆法/奇偶性双 OR 条件归约及 Stage 2 提案）；
  - 新增 `docs/PLAYGROUND_SKILL.md`、`docs/STUDENT_QUICKSTART.md` 及 `client/arena_client.py`；
  - 已本地通过 `scripts/verify_pr.py --mode static` 与 `pr-guard.yml` 检查，零触碰受保护文件。

### 3. `Deepmodeling-math/t2-crypto`
```bash
cd "/Users/newtides/Library/Mobile Documents/com~apple~CloudDocs/DP数学攻关赛/t2-crypto"
git push -u origin feat/v2-obstruction-blueprint-playground
```
- **PR 标题**：`docs(arena): add Phase 0 obstruction map, Stage 2 blueprint & Playground client kit`
- **PR 摘要**：
  - 新增 `docs/obstruction-map.json`（`OBS-T2-01` `A=I₂, q=3, B=2` 鸽巢紧性零解反例、`OBS-T2-02` M5 误链 M2 `ℓ₁²=m²` 陷阱、`OBS-T2-03` LWE 模 `q` 回绕陷阱）；
  - 新增 `docs/blueprint-v2.json`（Stage 1 拆解 + 4 项 Stage 2 审题提案：CRHF、Minkowski、Search-to-Decision LWE、GapSVP/SIVP）；
  - 新增 `docs/PLAYGROUND_SKILL.md`、`docs/STUDENT_QUICKSTART.md` 及 `client/arena_client.py`；
  - 已本地通过 `scripts/verify_pr.py --mode static` 与 `pr-guard.yml` 检查，零触碰受保护文件。

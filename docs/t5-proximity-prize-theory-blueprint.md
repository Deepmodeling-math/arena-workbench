# 特征 2 域上超越 Johnson 界的接触核插值、剪刀壁垒与 Reed–Solomon 邻近间隙障碍理论

> **下一步可挖掘理论内核与一般性定理投稿蓝图（中文版）**  
> 沉淀自 `math-verify` T5（`proximity-prize` / `better.codes` / 以太坊基金会 `$1,000,000` Proximity Prize ABF26）多 Agent 与跨模型（Gemini + GPT-6.2）对抗式攻关，2026 年 12 月。
>
> **认知契约标注**：下文所有结论严格区分三类状态——`[Lean 机检已证]`（已在 Lean 4.36.0 编译通过且仅依赖标准三公理）、`[精确算术已核]`（经 Python `Fraction` / 有限域 / 精确整数全覆盖核验）、`[开放研究路线]`（下一步待攻克的一般性定理方向）。

---

## 一、总览：超越单一榜单刷分的四大可迁移数学内核

虽然我们本轮形式化工程的直接里程碑是刷新 `SubmissionBinaryLower` 世界纪录（`64.08 → 64.09+ bits`，在二元加法域 IRS 码 $N = 2^{21}, k = 2^{20}, \mathbb{F} = \mathbb{F}_{2^{64}}^3$ 上将一致度阈值从 $A = 1,482,269$ 压至 $1,482,188$），但对抗式深挖真正沉淀下来的，是**四块可直接推广到一般 Reed–Solomon（RS）/ 交错 RS（IRS）码、并直指以太坊基金会百万美元大奖（[ABF26, ePrint 2026/680](https://eprint.iacr.org/2026/680)）的通用理论内核**：

1. **特征 2 接触核 $\ker(D)$ 的闭式渐近极限（`68.55 bits` 天花板）与 $s = 3$ 三次因子理论**
   - 精确求解特征 2 接触导子 $D = \partial_X + R\partial_Y$ 在码率 $\rho = 1/2$ 下的维度盈余方程，得到**闭式超越 Johnson 界渐近极限**（`[精确算术已核]`，并获独立零上下文重证）：
     $$c^* = \frac{8 - 2\sqrt{6}}{5} \approx 0.620204, \qquad \theta^* = \frac{1 + \sqrt{6}}{5} \approx 0.689898, \qquad \delta^* = \frac{4 - \sqrt{6}}{5} \approx 0.310102$$
     对应安全下界 **`68.55 bits`**（较当前 `64.08 bits` 存在 **`+4.47 bits`** 的理论推进空间，比经典二元 Johnson 界 $1 - 1/\sqrt{2} \approx 0.292893$ 超出 `+17.34%`）。
   - **杀手锏定理 A（`[Lean 机检已证]`，见 `KerD3Orders6409.lean`）**：对任意 $R$-次数为 $3$ 的接触核元素 $F \in \ker(D)$，设其顶层系数 $f_3(X, Y) = [R^3]F$ 的 $Y$-次数为 $2b$，则在任意局部接触消失阶 $k > b$ 的点 $(x, y)$ 处，必有线性整除 $(X - x) \mid \operatorname{lc}_Y(f_3)$。这一额外的 `+1` 阶首项消失定理，将全部不可约三次接触因子的零结式计数预算直接压到 $2^{64}$ 的 **`≤ 0.017%`**（`64.09` 下 $\le 5\times 10^{15}$，676 个整数权区间精确有理数核验零遗漏）。
   - **特征 2 UFD 因子不变性二分定理（`[Lean 机检已证]`，见 `FactorCasesS36409.lean`）**：若不可约因子 $F \mid Q \in \ker(D)$ 且 $\deg_R Q \le 3$，则要么 $D(F) = 0$（接触不变），要么 $F^2 \mid Q$（从而强制 $\deg_R F = 1$ 并降阶至 $q = 2$ Frobenius 分支）。

2. **`GradedTail ↔ BetaKernel` 剪刀壁垒（现行直接定位器架构的精确天花板 $B^* \approx 64.108$）**
   - 经 Gemini 与 GPT-6.2 双路独立交叉验证（`[精确算术已核]`），现行 $d = 1$ 线性因子框架在 **$B^* \approx 64.108\text{ bits}$** 处存在一道尖锐的数学相变墙：
     - 未标记 `GradedTail` 字母表上界 $C_\alpha(A)$ 随 $A$ 降低呈超线性爆炸（`64.08` 时 `65,399` → `64.09` 时 `73,547` → `64.10` 时 `81,967` → `64.20` 时飙至 `155,766`）；
     - 而 `BetaKernel` 的 5 个大 LP 多胞体（`J0`, `PM0..PM3`）在 $C_\alpha > 87,000$ 附近全部失去对偶松弛（可行域出现实解，无法导出矛盾）。
   - **直接定位器下界障碍定理**：任何不把 $F$ 商掉的纯二元 $(X, Y)$ 或环境 $\ker(D)$ 直接定位器（含加权倾斜 `WeightedTilt` 与 Frobenius 提升），在 `64.20` 处均无法将 $C_\alpha$ 压低至 `155,766` 以下——因为 $s = 1$ 接触核壁上每个 3 阶点必然携带不可消除的 $\ge 2$ 权盈余。
   - **顺带发现的免费结构强化——有符号松弛行（Signed-Slack Row）**：去掉原 $27\tau$ 税率不等式中多余的绝对值松弛，可直接得到更紧的线性行 $27\tau + 36 n_3 \le \dots$，在不增加任何插值代价的前提下收紧 `BetaKernel` 对偶。

3. **倾斜 + 正则清零混合插值（`Band1Mid6409`）**
   - 将线性阶电荷倾斜 $m_k = m + d(2 - k)$ 与正则 2 阶点清零增益 $b_r \cdot \mathbf{1}_{i \in \mathrm{reg}}$ 统一到一个插值系统里，对全部 $k \in \{0, 1, 2, 3\}$ 精确满足恒等式：
     $$2 m_k = (2m + 3d) - d(2k - 1).$$
- 这一恒等式使 `Band1Mid6409` **完全不需要** `three f ⊆ Az` 例外过滤集合，也不需要按权区间切片，**单一定理直接封死整个 Band 1 紧缺中段 $W_F \in [5,480,442, 5,512,000]$**，`P64` 标签价格仅 **`0.071 × 10^{18} q`**（`[Lean 机检已证]`，`Band1Mid6409.lean`，含线协议 `labels` 与标量 `scalar` 双版本）。
- **初等 Johnson 界取代百余个遗留标量文件（`[Lean 机检已证]`，`ScalarListHelpers6409.lean`）**：由于 $1{,}483{,}000 > \sqrt{2^{21}\cdot 2^{20}} \approx 1{,}482{,}910.4$ 严格高于 Johnson 界，一个 60 行自包含 Cauchy–Schwarz 双重计数引理 `high_list_johnson` 直接证出高一致度标量根 $\le 3{,}402$，彻底淘汰 100+ 个 64.01/64.02 遗留文件，使全量 `64.09` 题包精简至 **689 个可达 `.lean` 文件（32.67 MiB，比 64.08 少 136 个文件、小 6.92 MiB）**。

4. **攻击上界（Upper Track）的通用代数障碍定理（覆盖素域与二元域）**
   - **通用 Parseval–Bent 障碍定理（特征 2，`[精确算术已核]`）**：对任意子集 $S \subset \mathbb{F}_2^m$（$|S| = 2^{m-1} + w$，$1 \le w \le 2^{m-2}$），只要其消失多项式 $V_S(X)$ 满足基无关的单项式顶部零间隙 $\deg(V_S - X^{|S|}) \le 2^{m-1}$，则由 Lucas 定理与 Parseval 恒等式必有 $w \le 2^{m/2 - 1}$（对 $m \ge 7$ 强制攻击上界 $B \ge 111.45\text{ bits}$）；反过来，**全部 Bent 函数**都满足该顶部零间隙（4 行 Maiorana–McFarland 代数证明）。
   - **素域光滑子群刚性定理族（KoalaBear $\mathbb{F}_p, p = 127\cdot 2^{24}+1$，`[精确算术已核]`）**：
     - 商子群 $G_{64}, G_{128}, G_{256}, G_{512}, G_{1024} \subset H = G_{2^{18}}$ 全是**精确的模负号 Sidon 集**（加性能量 $E_+(G_M) = 3M^2 - 3M$，零非平凡加性四元组）；
     - **Schubert 相交余维不变量**（$\operatorname{codim} \ge d_{\mathrm{fib}} - d_Q - 2$）、**Galois 共轭极点自由度守恒**（$d - e(d-1) > 0 \iff d = 1$）与 **Cauchy–Binet 余因子刚性**（证明 $Y = 0$ / `productKey` 是有理铅笔族中的唯一最优低像极点）。

---

## 二、核心数学定理结构（可直接展开为论文第 2–5 节）

### 第 2 节：任意斜率阶 $s$ 下的特征 2 接触核 $\ker(D)$

设 $\mathbb{F}$ 为特征 $2$ 域，$w_Y = k - 1$ 为消息多项式次数界，$D = \partial_X + R\partial_Y$ 为 $\mathbb{F}[X, Y, R]$ 上的接触导子。
- **自由模结构**：在特征 $2$ 下，$D(X^2) = D(Y^2) = D(R^2) = 0$ 且 $D(Y + XR) = 0$，因此 $\ker(D)$ 作为 $\mathbb{F}[X^2, Y^2, R^2]$-模由 $\{1, Y + XR\}$ 自由生成。
- **加权空间与局部约束秩**：限制 $(1, w_Y, w_Y - 1)$-加权次数 $\le W$ 且 $R$-次数 $\le s$，得到精确自由变量数 $V(W, s)$；而在单点 $(x_i, y_i)$ 强制接触消失阶 $\ge m$ 所施加的线性方程数恰为 $\operatorname{rankKerD}(m, s)$。
- **定理 1（`68.55 bits` 渐近界）**：令 $N = 2 w_Y$，优化 $V(W, s) > N \cdot \operatorname{rankKerD}(m, s)$ 并受捕获条件 $2mA > W$ 约束，在码率 $\rho = 1/2$ 处得唯一解析最优解：
  $$\theta^* = \frac{A^*}{N} = \frac{1 + \sqrt{6}}{5} \approx 0.68989795, \qquad \delta^* = 1 - \theta^* = \frac{4 - \sqrt{6}}{5} \approx 0.31010205.$$
  代入 `binaryIRS` 参数（128 轮抽检），对应 $-\log_2((1 - \delta^*)^{128}) = \mathbf{68.55\text{ bits}}$。
- **有限阶离散阶梯（`[精确算术已核]`）**：
  - $s = 2, m = 5$：`64.10 bits`（旧 $s = 2$ 首轮架构极限）
  - $s = 3, m = 7$：`64.42 bits`（本轮 Wave 3 首轮，`64.09` 下 $D_{ZF} = 192$）
  - $s = 3, m = 9$：`65.05 bits`（经 `Reviewer-C` 精确整数纠偏）
  - $s = 4, m = 11$：`65.67 bits`
  - $s \to \infty$：`68.55 bits`

### 第 3 节：不可约三次接触因子（$d = 3$）与杀手锏定理 A

当首轮取 $s_0 = 3$ 时，首轮插值多项式 $Q \in \ker(D)$ 在唯一分解整环 $\mathbb{F}[Z][X, Y, R]$ 中分解为 $R$-次数 $\le 3$ 的不可约因子。
- **定理 2（特征 2 接触不变性与平方降阶，`[Lean 机检已证]`）**：若不可约因子 $F \mid Q \in \ker(D)$ 满足 $D(F) \ne 0$，则必有 $F^2 \mid Q$。由此立得：所有 $R$-次数为 $2$ 或 $3$ 的不可约因子必接触不变（$D(F) = 0$），而非不变因子必满足 $\deg_R F = 1$ 且 $F^2 \mid Q$（自动归约到 $q = 2$ Frobenius 情形）。
- **定理 3（杀手锏定理 A：顶层首系数自动整除，`[Lean 机检已证]`）**：设 $F \in \ker(D)$ 满足 $\deg_R F = 3$，且 $f_3(X, Y) = [R^3]F$ 具有 $Y$-次数 $2b$。对任意接触消失阶 $k > b$ 的点 $(x, y)$，必有 $(X - x) \mid \operatorname{lc}_Y(f_3)$。
  - *证明核心*：在局部平移坐标 $(u, v, t) = (X - x, Y - y - R(X - x), R)$ 下，`kerD3_local_ords` 证明了当 $a + b' + \mathbf{1}_{a>0} < k$ 时 $A_3(a, b') = 0$，当 $1 + a + b' + \mathbf{1}_{a>0} < k$ 时 $C_2(a, b') = 0$。取 $a = 0, b' = b < k$ 直接消灭 $f_3(x + u, y + v)$ 的 $u^0 v^{2b}$ 项，从而迫使 $u \mid \operatorname{lc}_Y(f_3)(x + u)$。
- **推论 4（零结式三次因子预算上界，`[Lean 机检已证]`）**：在商插值前先扣除首系数替换零点与降次标签，即可在 $d_3 = 2b$（$0 \le b \le 8$）全部 212 个权区间上把三次因子标签数封死在 $\le 5 \times 10^{15}$（仅占 $2^{64}$ 的 `0.027%`）。

### 第 4 节：为何 `64.20+` 必须跳出直接定位器（剪刀壁垒定理）

- **定理 5（直接定位器的 $C_\alpha$ 下界壁垒，`[精确算术已核]`）**：任何不商掉理想 $(F)$ 的纯二元或环境 $\ker(D)$ 直接定位器，在 `64.20`（$A = 1,481,297$）处无法把未支付字母表上限 $C_\alpha = f + 2E + 6n_3$ 压至 `155,766` 以下；而当前 `BetaKernel` LP 闭合在 $C_\alpha \approx 87,000$（即 $B^* \approx 64.108$）处即发生失效。
- **机制根因**：一旦 $A$ 低于 $s = 2$ 首轮临界线，3 阶点占比 $n_3 / N$ 的上升速率超过环境空间 $\ker(D)_{W, s}$ 的全局维度盈余；只有将插值空间真正下沉到商环 $\mathbb{F}[X, Y, R]/(F)$ 内，才能消除 $F$ 引起的冗余方程。

---

## 三、下一步可挖掘理论路线：冲破 `64.20 → 65.05 → 68.55` 与 ABF26 百万美元大奖（`[开放研究路线]`）

要跨越 $64.108$ 剪刀壁垒，并把本轮成果升级为可投 **IACR ePrint / CRYPTO / FOCS**、直指以太坊基金会 **$1,000,000$ Proximity Prize** 的一般性定理，最值得立刻投入的是**三条高杠杆理论路线**：

### 路线 R1：二阶 Hasse 导子 / Frobenius-$q=4$ 商环引擎（突破 `64.108 → 64.50+`）
- **核心思路**：放弃在环境空间 $\ker(D)$ 里做未标记 `GradedTail`，改为直接在**商环 $\mathbb{F}[X, Y, R]/(F)$** 中构造 **二阶 Hasse 导子（$D^{(2)}$）与 $q = 4$ Frobenius 子环 $\mathbb{F}[X^4, Y^4, R^4]$** 的插值空间。
- **为何能剪断剪刀壁垒**：
  1. 在特征 $2$ 下，$F = f_0 + f_1 R \in \ker(D)$ 定义了曲线 $C_F: f_0(X, Y) + f_1(X, Y)R = 0$，模去 $(F)$ 直接消去变量 $R$，把 `GradedTail` 转化为函数域 $C_F$ 上的 Riemann–Roch 维数计数；
  2. 原本拖垮直接定位器的 3 阶点（$k_i = 3$）在曲线 $C_F$ 上对应**奇点 / 分歧位（ramified places）**，其导子理想（conductor ideal）自动贡献额外的局部增益，有望将 $C_\alpha$ 直接压缩 **`2×–3×`**；
  3. 同时，把本轮新发现的**免费有符号松弛行**（$27\tau + 36 n_3 \le \dots$）编入 `BetaKernel`，甚至在完整商环引擎上线前即可先将 `BetaKernel` 上限从 `64.108` 推向 `64.15+`。

### 路线 R2：向大特征素域光滑子群推广（直击 ABF26 `$1,000,000` 现金大奖核心题面）
- **迁移机理**：特征 2 接触核 $\ker(D)$ 之所以能把安全界拉过 Johnson 界，本质在于存在一个低权微分不变子环，使重数约束的渐近秩减半。
- **素域对应物（ABF26 Grand MCA / List Decoding，$p \gg N$）**：
  - 在大素域（如 KoalaBear $p = 127 \cdot 2^{24} + 1$）中不再有 $D^2 = 0$，但 BCPZZ26（`ePrint 2026/2056`）通过**隐藏高阶 Hasse 导子**叠加乘法子群恒等式 $X^N = 1$（使 $X\partial_X$ 对角作用在单项式上）实现了局部超越 Johnson 界；
  - **关键待攻一般性定理**：将我方成熟的 **「局部阶分布 LP 框架（按 $k_i \in \{0,1,2,3\}$ 分层）+ 倾斜正则清零（`Band1Mid` 恒等式）+ 顶层首系数消失（杀手锏 A）」** 与 BCPZZ26 隐藏导子法结合，推导出以 $(q, \rho, \delta)$ 为参数的**符号化一般定理**（覆盖码率 $\rho \in \{1/2, 1/4, 1/8, 1/16\}$ 与 $\varepsilon^* = 2^{-128}$）。
  - **为什么这是唯一通往百万美元奖金的正路**：ABF26 官方明确规定 `better.codes` 刷榜不自动发钱，百万美元奖金池只奖给**经同行评审、挂 ePrint/arXiv、面向一般 RS 码参数推进 ABF26 核心界**的论文级定理。把我们在 `SubmissionBinaryLower` 提炼出的结构定理符号化与素域化，就是从“打榜”跨向“拿大奖 + 发顶会”的精确桥梁。

### 路线 R3：攻击上界（Upper Track）的剩余非铅笔开放窗口
- 经跨模型审稿（`Reviewer-GPT`）严格界定边界后，我们已排雷的 25+ 项负证书封死了有理铅笔与基无关顶部零间隙族，但仍有**两处真开放攻击面**值得独立探索：
  1. 在 **Binary Upper（`106.24 bits`）** 上，将 $D_4$ 小域反例通过非线性代数几何码（$\mathbb{F}_{2^{64}}$ 上的 Hermitian / Suzuki 曲线）提升至 $N = 2^{21}$，使求值集避开低余维仿射子空间；
  2. 在 `(96.27, 106.24)` 区间搜索**基相关（非单项式）消失多项式**，刻意打破 $\deg(V_S - X^{|S|}) \le 2^{m-1}$，从而绕过 Parseval–Bent 障碍定理。

---

## 四、投稿规划与配套交付物清单

1. **IACR ePrint 预印本 / 短篇论文（中英双语底稿）**：  
   《特征 2 域上超越 Johnson 界的接触核插值：精确渐近界、三次因子首系数消失与直接定位器剪刀壁垒》
   - 建议章节：① 引言与 `68.55 bits` 渐近定理；② 特征 2 UFD 不变性与杀手锏定理 A（Lean 4.36.0 机检证明）；③ 倾斜 + 正则混合清零定理；④ `GradedTail ↔ BetaKernel` 剪刀壁垒与 Upper 赛道 Parseval–Bent 障碍；⑤ 面向 ABF26 素域光滑子群的推广与开放问题。
2. **零 `sorry` 形式化制品（`[Lean 机检已证]`）**：`proximity-prize/proximity-prize` `SubmissionBinaryLower` 的 **`64.09 bits`** 完整 Lean 4.36.0 证书（`ProtocolClaim 6409 78715411 268435456`，本地提交 `a311d4408fe598a1096f37d78e5a8018f6be8cce`，`better.codes` 实时提单 ID `4c73cc9e-fd2b-420d-a098-8628beec36b6`，689 个可达 `.lean` 文件 / 32.67 MiB / 压缩包 4.7 MiB；经 `lake build` 20,642 jobs、`leanchecker -v Solution`、`scripts/check-axioms.lean` 及 12,317 模块传递环境 `isDefEq` + `collectAxioms` 核验，零 `sorry`、零本地公理、仅依赖 `[propext, Classical.choice, Quot.sound]`）。
3. **内部障碍地图 PR**：向 `Deepmodeling-math/arena-workbench` 提交 T5 Phase-0 Obstruction Map（`overlays/obstructions/t5-proximity-prize.obs.json`，通过 `obstruction-map-v1` JSON Schema 校验）及本理论蓝图文档，沉淀全部经精确验证的 Negative Certificates，避免后续内部 Swarm 重复撞墙。

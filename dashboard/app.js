(() => {
  const I18N = {
    zh: {
      brandTitle: 'Formal Math Collaboration Arena',
      brandSub: '7 赛道 · 70–80 人多 Agent 形式化数学协作中枢 · 原生 /mcp · 障碍地图 · 零 LLM 元认知',
      modeV2: 'Live + Mesh v2.1',
      modeLive: '纯线上实况',
      tabBlueprint: '赛题拆解与进度拓扑',
      tabObstructions: '障碍地图与假设空间',
      tabCollab: '70–80人协作与共享池',
      tabExperiments: '80-Agent 压测与实验',
      tabAudit: '双榜单与 CI 审计',
      kpiVerified: '已验真主节点 (Live)',
      kpiVerifiedSub: '0 sorry · 标准三公理白名单',
      kpiSlots: '并发任务槽位 / 活跃租约',
      kpiObstructions: '已验真障碍 / 闸门拦截',
      kpiPool: '共享引理池 / 排雷分红',
      kpiCi: 'CI 流水 / 题面完整性',
      ctrlCritical: '高亮关键路径',
      ctrlSubgoals: '展开 AND-OR 子树',
      ctrlResetView: '重置视图',
      dagTitle: '交互式引理依赖与 AND-OR 归约拓扑图',
      dagSub: '含 ★ CRUX 生死节点、活跃并发租约人数、已证伪止损分支；点击任意节点查看冻结 Spec.lean 源码',
      legDone: '已验真 DONE',
      legFrontier: '可认领前沿',
      legCrit: '关键路径 / CRUX',
      legSub: 'AND-OR 子目标',
      legRefuted: '已证伪止损',
      routesTitle: 'AND-OR 归约路线与二级递归拆解清单',
      routesSub: '同一父目标允许多条 OR 路线竞争；已证伪路线保留归档避免 70–80 位同学重复踩坑',
      regTitle: '边界回归案例 & Stage 2 审题提案',
      regSub: '冻结 Spec.lean 零改动；展示 Phase 0 验真反例与后续赛道提案',
      hmTitle: '假设空间正交网格（MAP-Elites Coverage Matrix）',
      hmSub: '打破同源坍缩：一眼看清死路象限、拥挤象限与高新颖空白象限，新分支须回答“绕过哪条障碍”',
      obsCardsTitle: '可执行障碍地图（Verified Obstruction Map）',
      obsCardsSub: '每条障碍均经 Python/组合/格计算脚本真实构造并验证，零 LLM 幻觉',
      gateLogTitle: '双层立项与四道止损闸门裁决流水（Gate 1–4）',
      gateLogSub: '双反向硬测试自动秒拒违背极端正例或未过反例敏感性的平庸拆题；记录 Gate 4 优雅止损与排雷悬赏',
      poolTitle: '赛中实时共享已验真引理池（Shared Verified Pool）',
      poolSub: '打破 Bohrium Playground 赛期孤岛：验真通过即入池，全班同学 `arena_client.py sync` 秒级拉取并 `import` 复用',
      leaseRadarTitle: '实时并发软租约雷达（Active Leases · L1–L4）',
      leaseRadarSub: 'ProofMesh 能力分层派单 + 碰撞隔离文件路径，防止 80 人扎堆撞车',
      provTitle: '跨 Agent / 跨文件引理依赖血缘（Provenance）',
      provSub: '静态扫描 Proofs/*.lean 引用 + Hub 跨同学真实 Citation 链路',
      handoffTitle: '结构化交接包与排雷证书黑板（Handoffs & Kill Bounties）',
      handoffSub: '固定 commit、最小卡点与死路反例共享；提交 Negative Certificate 自动获排雷悬赏',
      guardAuditTitle: '全赛道冻结题面与 Roadmap v2.1 兼容性实时审计',
      guardAuditSub: '验证 Lean 仓 scripts/spec_checksums.json SHA-256（含 T3-A 前沿主导哈希）与 Track B 零浮点见证兼容',
      metacogTitle: '零 LLM 确定性元认知与 2 阶段重规划告警（Metacognition & NEEDS_REPLAN）',
      metacogSub: '自动识别 SAME_CLASS_REPEAT / FAMILY_SPREAD / STUCK_CHAIN / HIGH_CHURN / STALE_LEASE，及时阻断盲目重试',
      negCacheTitle: '结构化失败缓存与信任边界隔离（negative_cache · Spotlight）',
      negCacheSub: '严格分离 [COMPILER-VERIFIED] 编译器报错与 [AGENT-HYPOTHESIS · untrusted_peer] 同伴猜测，防止跨 Agent 提示词注入',
      skeletonTitle: 'L3 闭微洞证明骨架池（Closed Micro-Hole Skeletons）',
      skeletonSub: '强模型架构师将难题拆成 1–8 个无自由变量闭命题微洞，自动派生 L1/L2 并发任务并保留 20% 衰减拆题分红',
      pgAttemptsTitle: '线上 Bohrium Playground 实时评测记录与人机协同实体（Live Actors & Attempts）',
      pgAttemptsSub: '同步自 math.verifytask.cn/api/arena：展示人类/AI Agent 实体与 Playground 得分实况',
      expChartTitle: '五种多 Agent 协作范式多维指标对比',
      expChartSub: '切换指标维度，比较不同拓扑在同预算、同冻结题面下的产出与协同效率',
      royaltyTitle: '70–80 人四维协作分红榜（Arena Mesh Hub · 压测实况）',
      royaltySub: '个人独立计分 + 协作激励相容：首证分 + 拆题 30% 架构分红 + 跨人引用分红 (+15/人) + 排雷/压缩奖励',
      lbTitle: '线上 GitHub 贡献榜（Live · math.verifytask.cn）',
      colUser: '贡献者 / Agent',
      colTracks: '赛道',
      colMilestones: '节点',
      colPrs: '合入 PR',
      colCi: 'CI 通过',
      colScore: '积分',
      colFirst: '首证分',
      colDecomp: '拆题分红',
      colCite: '引用分红 (次)',
      colKill: '排雷/压缩',
      subTitle: 'PR 提交与防作弊拦截审计（Live）',
      subNote: '自动识别 sorry / 归约空转 / 题面篡改',
      ciTitle: '最新 CI 内核验真流水（GitHub Actions）',
      colTrack: '赛道',
      colBranch: '分支 / 事件',
      colCommit: 'Commit & 摘要',
      colActor: '触发者',
      colStatus: 'CI 结论',
      colTime: '更新时间 (UTC)',
      copied: '已复制到剪贴板',
      antiCheatBlocked: '防作弊拦截生效',
      ciPass: 'CI 验真通过',
      ciFail: 'CI 拒绝',
      ciRunning: '验真中',
      merged: '已合入',
      closed: '已关闭',
      open: '开放中',
    },
    en: {
      brandTitle: 'Formal Math Collaboration Arena',
      brandSub: '7 Tracks · 70–80 Student Multi-Agent Mesh + Native /mcp · Obstruction Maps · Zero-LLM Metacognition',
      modeV2: 'Live + Mesh v2.1',
      modeLive: 'Live Only',
      tabBlueprint: 'Blueprint DAG',
      tabObstructions: 'Obstructions & Coverage',
      tabCollab: '70–80 Collab & Pool',
      tabExperiments: '80-Agent Stress & Lab',
      tabAudit: 'Leaderboards & CI',
      kpiVerified: 'Verified Milestones (Live)',
      kpiVerifiedSub: '0 sorry · Standard 3-Axiom Whitelist',
      kpiSlots: 'Concurrent Slots / Active Leases',
      kpiObstructions: 'Verified Obstructions / Blocked',
      kpiPool: 'Shared Pool / Kill Bounties',
      kpiCi: 'CI Runs / Spec Integrity',
      ctrlCritical: 'Critical Path',
      ctrlSubgoals: 'Expand AND-OR Subtree',
      ctrlResetView: 'Reset View',
      dagTitle: 'Interactive Dependency & AND-OR Reduction Blueprint DAG',
      dagSub: 'Shows ★ CRUX nodes, active concurrent lease badges, and REFUTED branches; click any node to inspect Spec.lean',
      legDone: 'Verified DONE',
      legFrontier: 'Unlocked Frontier',
      legCrit: 'Critical Path / CRUX',
      legSub: 'AND-OR Subgoal',
      legRefuted: 'Refuted / Pruned',
      routesTitle: 'AND-OR Reduction Routes & Level-2 Decomposition',
      routesSub: 'Competing OR routes can close a parent; refuted dead ends stay archived to protect peers',
      regTitle: 'Boundary Regressions & Stage 2 Spec Proposals',
      regSub: 'Frozen Spec.lean untouched; displays Phase 0 counterexamples & future proposals',
      hmTitle: 'Hypothesis Space Coverage Grid (MAP-Elites)',
      hmSub: 'Breaks mode collapse: spot dead-end cells, crowded paths, and frontier blank quadrants at a glance',
      obsCardsTitle: 'Verified Obstruction Map (Phase 0)',
      obsCardsSub: 'Every obstruction backed by executable Python combinatorial/number-theory/lattice witnesses',
      gateLogTitle: 'Admission & Early-Stopping Gate Log (Gate 1–4)',
      gateLogSub: 'Dual-reverse executable tests reject naive sketches at 0 compute cost; tracks Gate 4 kills & bounties',
      poolTitle: 'Live Shared Verified Lemma Pool',
      poolSub: 'Breaks Playground active-event isolation: peers pull via `arena_client.py sync` and cite upstream lemmas',
      leaseRadarTitle: 'Active Soft Lease Radar (L1–L4)',
      leaseRadarSub: 'ProofMesh capability-aware dispatch + zero-conflict file paths',
      provTitle: 'Cross-Agent / Cross-File Provenance',
      provSub: 'Static Lean Proofs/*.lean scans + Hub cross-student citation links',
      handoffTitle: 'Structured Handoffs & Negative Certificates',
      handoffSub: 'Fixed commits, minimal blockers, and Negative Certificates earning Kill Bounties',
      guardAuditTitle: 'All-Track Frozen Spec & Roadmap v2.1 Compatibility Audit',
      guardAuditSub: 'Verifies Lean scripts/spec_checksums.json SHA-256 (incl. T3-A Frontier hash) & Track B witness schemas',
      metacogTitle: 'Zero-LLM Deterministic Metacognition & 2-Stage Replan Alerts',
      metacogSub: 'Detects SAME_CLASS_REPEAT, FAMILY_SPREAD, STUCK_CHAIN, HIGH_CHURN, and STALE_LEASE with zero LLM calls',
      negCacheTitle: 'Structured Negative Cache & Trust-Boundary Isolation',
      negCacheSub: 'Strictly separates [COMPILER-VERIFIED] Lean errors from spotlighted [AGENT-HYPOTHESIS · untrusted_peer] notes',
      skeletonTitle: 'L3 Closed Micro-Hole Proof Skeletons',
      skeletonSub: 'Architects split hard goals into 1–8 closed micro-hole chores for L1/L2 peers with 20% ancestor decay royalty',
      pgAttemptsTitle: 'Live Bohrium Playground Attempts & Human/Agent Actors',
      pgAttemptsSub: 'Synced from math.verifytask.cn/api/arena: human/AI actor roster and scored Playground attempts',
      expChartTitle: '5-Mode Collaboration Paradigm Comparison',
      expChartSub: 'Compare topologies under fixed spec and token budget',
      royaltyTitle: '70–80 Student 4-Pillar Royalty Leaderboard (Arena Mesh Hub)',
      royaltySub: 'Individual accountability + collaboration royalties: First-Verify + 30% Decomp + Citation (+15/peer) + Kill/Compact',
      lbTitle: 'Live GitHub Leaderboard (math.verifytask.cn)',
      colUser: 'Contributor / Agent',
      colTracks: 'Tracks',
      colMilestones: 'Nodes',
      colPrs: 'Merged PRs',
      colCi: 'CI Pass',
      colScore: 'Points',
      colFirst: 'First-Verify',
      colDecomp: 'Decomp 30%',
      colCite: 'Citations',
      colKill: 'Kill/Compact',
      subTitle: 'PR Submissions & Anti-Cheat Audit (Live)',
      subNote: 'Flags sorry / vacuous reductions / spec tampering',
      ciTitle: 'Recent CI Kernel Verification Runs',
      colTrack: 'Track',
      colBranch: 'Branch / Event',
      colCommit: 'Commit & Summary',
      colActor: 'Actor',
      colStatus: 'CI Status',
      colTime: 'Updated (UTC)',
      copied: 'Copied to clipboard',
      antiCheatBlocked: 'Anti-Cheat Blocked',
      ciPass: 'CI PASS',
      ciFail: 'CI REJECTED',
      ciRunning: 'RUNNING',
      merged: 'MERGED',
      closed: 'CLOSED',
      open: 'OPEN',
    },
  };

  const state = {
    lang: 'zh',
    viewMode: 'v2',
    activePanel: 'blueprint',
    activeTrack: 't0-ekr',
    selectedNodeId: 'M3',
    highlightCritical: true,
    showSubgoals: true,
    activeMetric: 'weighted_score',
    lemmaQuery: '',
    data: null,
  };

  const esc = (s) =>
    String(s ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');

  const SUB_MAP = { '0': '₀', '1': '₁', '2': '₂', '3': '₃', '4': '₄', '5': '₅', '6': '₆', '7': '₇', '8': '₈', '9': '₉', n: 'ₙ', k: 'ₖ', d: 'ₔ', i: 'ᵢ', q: 'q' };
  const SUP_MAP = { '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', n: 'ⁿ', i: 'ⁱ' };
  const fmtMath = (s) =>
    String(s ?? '')
      .replace(/_\{([0-9nkdiq]+)\}/g, (_, m) => [...m].map((c) => SUB_MAP[c] || c).join(''))
      .replace(/\^\{([0-9ni]+)\}/g, (_, m) => [...m].map((c) => SUP_MAP[c] || c).join(''));

  const t = (k) => (I18N[state.lang] && I18N[state.lang][k]) || k;
  const fmtTime = (iso) => (iso ? String(iso).replace('T', ' ').replace('Z', '') : '—');

  function truncateVisual(str, maxUnits) {
    const s = String(str ?? '');
    let units = 0;
    let out = '';
    for (const ch of s) {
      const code = ch.codePointAt(0) || 0;
      const w = code > 0x2e7f ? 2 : 1;
      if (units + w > maxUnits) return out + '…';
      out += ch;
      units += w;
    }
    return out;
  }

  function showToast(msg) {
    const el = document.getElementById('toast');
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(showToast._tid);
    showToast._tid = setTimeout(() => el.classList.remove('show'), 2000);
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(() => showToast(t('copied'))).catch(() => {});
    } else {
      const ta = document.createElement('textarea');
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      ta.remove();
      showToast(t('copied'));
    }
  }

  function applyStaticI18n() {
    document.documentElement.lang = state.lang === 'zh' ? 'zh-CN' : 'en';
    document.getElementById('lang-toggle').textContent = state.lang === 'zh' ? 'EN' : '中文';
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const k = el.getAttribute('data-i18n');
      if (k) el.textContent = t(k);
    });
  }

  function renderCiPill(ci) {
    if (!ci) return `<span class="badge-muted">NO RUN</span>`;
    if (ci.status !== 'completed') return `<a class="badge-amber" href="${esc(ci.url)}" target="_blank" rel="noopener">● ${t('ciRunning')}</a>`;
    if (ci.conclusion === 'success') return `<a class="badge-green" href="${esc(ci.url)}" target="_blank" rel="noopener">✓ ${t('ciPass')}</a>`;
    return `<a class="badge-red" href="${esc(ci.url)}" target="_blank" rel="noopener">✕ ${t('ciFail')}</a>`;
  }

  function getActiveTrack() {
    const tracks = (state.data && state.data.tracks) || [];
    return tracks.find((tr) => tr.id === state.activeTrack) || tracks[0] || null;
  }

  function getVisibleSubgoals(track) {
    if (!track || state.viewMode === 'live' || !state.showSubgoals) return [];
    return track.subgoals || [];
  }

  function getVisibleRoutes(node) {
    if (!node) return [];
    const routes = node.reductions || [];
    return state.viewMode === 'live' ? routes.filter((r) => r.origin !== 'blueprint_v2') : routes;
  }

  function renderTrackTabsInto(containerId) {
    const tracks = (state.data && state.data.tracks) || [];
    const el = document.getElementById(containerId);
    if (!el) return;
    el.innerHTML = tracks
      .map((tr) => {
        const mc = tr.milestone_counts || { done: 0, total: 0 };
        const active = tr.id === state.activeTrack ? 'active' : '';
        return `
          <button class="track-tab ${active}" data-track="${esc(tr.id)}" type="button">
            <span>${esc(tr.code)}</span>
            <span class="muted">${esc(tr.id)}</span>
            <span class="badge-green">${mc.done}/${mc.total}</span>
          </button>
        `;
      })
      .join('');
    el.querySelectorAll('.track-tab').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.activeTrack = btn.getAttribute('data-track');
        const tr = getActiveTrack();
        state.selectedNodeId = (tr && tr.analytics && tr.analytics.critical_path && tr.analytics.critical_path[0]) || 'M0';
        renderBlueprintPanel();
        renderObstructionsPanel();
        const dl = document.getElementById('btn-download-pool');
        if (dl) dl.href = `/api/hub/shared-bundle.tar.gz?track=${encodeURIComponent(state.activeTrack)}`;
      });
    });
  }

  /* ======================== TAB 1: SVG BLUEPRINT DAG ======================== */
  function renderBlueprintDag(track) {
    const svg = document.getElementById('dag-svg');
    if (!track) { svg.innerHTML = ''; return; }

    const milestones = track.milestones || [];
    const subgoals = getVisibleSubgoals(track);
    const critSet = new Set((track.analytics && track.analytics.critical_path) || []);
    const frontierSet = new Set((track.analytics && track.analytics.unlocked_frontier) || []);

    const layerMap = new Map();
    milestones.forEach((m) => {
      const L = Number(m.layer ?? 0);
      if (!layerMap.has(L)) layerMap.set(L, []);
      layerMap.get(L).push(m);
    });
    const layers = Array.from(layerMap.keys()).sort((a, b) => a - b);

    const nodeW = 176, nodeH = 74, colGap = 212, rowGap = 96, padX = 24, padY = 42;
    const positions = new Map();
    let maxMilestoneY = 0;

    layers.forEach((L, colIdx) => {
      const list = layerMap.get(L);
      const colHeight = list.length * nodeH + Math.max(0, list.length - 1) * (rowGap - nodeH);
      const startY = padY + Math.max(0, (220 - colHeight) / 2);
      list.forEach((m, rowIdx) => {
        const x = padX + colIdx * colGap;
        const y = startY + rowIdx * rowGap;
        positions.set(m.id, { x, y, w: nodeW, h: nodeH, type: 'milestone', data: m });
        maxMilestoneY = Math.max(maxMilestoneY, y + nodeH);
      });
    });

    const subW = 186, subH = 56, subCols = 4, subGapX = 204, subRowStep = 72;
    const l1Subs = [], l2Subs = [];
    const mIds = new Set(milestones.map((m) => m.id));
    subgoals.forEach((sg) => {
      if (mIds.has(sg.parent_id)) l1Subs.push(sg);
      else l2Subs.push(sg);
    });

    const subRow1Y = maxMilestoneY + 70;
    let maxSubL1Y = subRow1Y;
    if (l1Subs.length) {
      l1Subs.sort((a, b) => {
        const pa = positions.get(a.parent_id), pb = positions.get(b.parent_id);
        return (pa ? pa.x : 0) - (pb ? pb.x : 0) || a.id.localeCompare(b.id);
      });
      l1Subs.forEach((sg, idx) => {
        const row = Math.floor(idx / subCols), col = idx % subCols;
        const x = padX + col * subGapX, y = subRow1Y + row * subRowStep;
        positions.set(sg.id, { x, y, w: subW, h: subH, type: 'subgoal', level: 1, data: sg });
        maxSubL1Y = Math.max(maxSubL1Y, y + subH);
      });
    }

    const subRow2Y = l1Subs.length ? maxSubL1Y + 46 : subRow1Y;
    if (l2Subs.length) {
      l2Subs.sort((a, b) => {
        const pa = positions.get(a.parent_id), pb = positions.get(b.parent_id);
        return (pa ? pa.x : 0) - (pb ? pb.x : 0) || a.id.localeCompare(b.id);
      });
      let cursorX = padX, curRow = 0;
      l2Subs.forEach((sg) => {
        const parentPos = positions.get(sg.parent_id);
        const idealX = parentPos ? Math.max(padX, Math.min(parentPos.x, padX + (subCols - 1) * subGapX)) : padX;
        let x = Math.max(cursorX, idealX);
        if (x + subW > padX + subCols * subGapX) { curRow += 1; x = padX; }
        const y = subRow2Y + curRow * subRowStep;
        positions.set(sg.id, { x, y, w: subW, h: subH, type: 'subgoal', level: 2, data: sg });
        cursorX = x + subGapX;
      });
    }

    let maxX = 860, maxY = Math.max(330, maxMilestoneY + 36);
    positions.forEach((p) => { maxX = Math.max(maxX, p.x + p.w + 24); maxY = Math.max(maxY, p.y + p.h + 28); });
    svg.setAttribute('viewBox', `0 0 ${maxX} ${maxY}`);

    const parts = [`
      <defs>
        <marker id="arr-def" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#475569" /></marker>
        <marker id="arr-crit" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#fbbf24" /></marker>
        <marker id="arr-done" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#34d399" /></marker>
        <marker id="arr-sub" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#a78bfa" /></marker>
        <marker id="arr-ref" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1.5 L 8.5 5 L 0 8.5 z" fill="#f87171" /></marker>
      </defs>
    `];

    layers.forEach((L, colIdx) => {
      const x = padX + colIdx * colGap + nodeW / 2;
      parts.push(`<text x="${x}" y="24" text-anchor="middle" fill="#64748b" font-size="11" font-family="ui-monospace, monospace" font-weight="700">LAYER ${L}</text>`);
    });

    if (l1Subs.length) {
      parts.push(
        `<line x1="20" y1="${maxMilestoneY + 32}" x2="${maxX - 20}" y2="${maxMilestoneY + 32}" stroke="rgba(167,139,250,0.25)" stroke-dasharray="5 5" />`,
        `<text x="24" y="${maxMilestoneY + 52}" fill="#a78bfa" font-size="11" font-family="ui-monospace, monospace" font-weight="700">AND-OR REDUCTION SUBTREE · L1 (${l1Subs.length})${l2Subs.length ? ` + L2 RECURSIVE (${l2Subs.length})` : ''}</text>`
      );
    }

    milestones.forEach((m) => {
      const to = positions.get(m.id);
      (m.depends_on || []).forEach((depId) => {
        const from = positions.get(depId);
        if (!from || !to) return;
        const x1 = from.x + from.w, y1 = from.y + from.h / 2, x2 = to.x, y2 = to.y + to.h / 2;
        const dx = Math.max(40, (x2 - x1) * 0.45);
        const isCrit = state.highlightCritical && critSet.has(depId) && critSet.has(m.id);
        const isDoneEdge = String(from.data.status).toUpperCase() === 'DONE';
        const isSel = state.selectedNodeId === m.id || state.selectedNodeId === depId;
        const stroke = isCrit ? '#fbbf24' : isDoneEdge ? '#34d399' : '#475569';
        const marker = isCrit ? 'url(#arr-crit)' : isDoneEdge ? 'url(#arr-done)' : 'url(#arr-def)';
        parts.push(`<path d="M ${x1} ${y1} C ${x1 + dx} ${y1}, ${x2 - dx} ${y2}, ${x2} ${y2}" fill="none" stroke="${stroke}" stroke-width="${isCrit ? 2.6 : isSel ? 2.1 : 1.5}" stroke-opacity="${isCrit || isSel ? 0.95 : 0.65}" marker-end="${marker}" />`);
      });
    });

    subgoals.forEach((sg) => {
      const pPos = positions.get(sg.parent_id), cPos = positions.get(sg.id);
      if (!pPos || !cPos) return;
      const x1 = pPos.x + pPos.w / 2, y1 = pPos.y + pPos.h, x2 = cPos.x + cPos.w / 2, y2 = cPos.y;
      const midY = (y1 + y2) / 2;
      const isRef = String(sg.status || '').toUpperCase() === 'REFUTED';
      const isSel = state.selectedNodeId === sg.id || state.selectedNodeId === sg.parent_id;
      parts.push(`<path d="M ${x1} ${y1} C ${x1} ${midY}, ${x2} ${midY}, ${x2} ${y2}" fill="none" stroke="${isRef ? '#f87171' : '#a78bfa'}" stroke-width="${isSel ? 2.0 : 1.15}" stroke-dasharray="4 3" stroke-opacity="${isSel ? 0.95 : 0.45}" marker-end="${isRef ? 'url(#arr-ref)' : 'url(#arr-sub)'}" />`);
    });

    milestones.forEach((m) => {
      const p = positions.get(m.id);
      const st = String(m.status || 'OPEN').toUpperCase();
      const isDone = st === 'DONE', isFrontier = frontierSet.has(m.id), isCrit = state.highlightCritical && critSet.has(m.id), isSel = state.selectedNodeId === m.id;
      const activeClaims = state.viewMode === 'v2' ? Number(m.hub_active_claims || 0) : 0;
      const isCrux = state.viewMode === 'v2' && Boolean(m.is_crux);
      const isBp = Boolean(m.blueprint_decomp);
      const needsReplan = state.viewMode === 'v2' && m.hub_override && m.hub_override.status_override === 'NEEDS_REPLAN';
      const allowDisproof = Boolean(m.allow_disproof);

      let fill = isBp ? '#0e172b' : '#111c33', stroke = isBp ? '#475569' : '#334155', badgeFill = 'rgba(148,163,184,0.18)', badgeText = '#cbd5e1', badgeLabel = isBp ? 'SUBLEMMA' : st;
      if (isDone) { fill = '#0d2624'; stroke = '#34d399'; badgeFill = 'rgba(52,211,153,0.22)'; badgeText = '#34d399'; badgeLabel = '✓ DONE'; }
      else if (needsReplan) { fill = '#2b1318'; stroke = '#f87171'; badgeFill = 'rgba(248,113,113,0.24)'; badgeText = '#f87171'; badgeLabel = '⚠ REPLAN'; }
      else if (allowDisproof) { fill = '#1f1535'; stroke = '#a78bfa'; badgeFill = 'rgba(167,139,250,0.24)'; badgeText = '#c4b5fd'; badgeLabel = '⇄ DISPROOF'; }
      else if (isFrontier) { fill = '#0e2239'; stroke = '#38bdf8'; badgeFill = 'rgba(56,189,248,0.22)'; badgeText = '#38bdf8'; badgeLabel = '● FRONTIER'; }
      if (isCrit && !isDone && !needsReplan) stroke = '#fbbf24';
      if (isSel) stroke = '#ffffff';

      const titleShort = truncateVisual(fmtMath((state.lang === 'zh' && m.title_zh) ? m.title_zh : m.title), 22);
      const metaItems = [m.owner ? `@${m.owner}` : (m.tier || m.difficulty || (isBp ? 'graph-v1' : '')), m.weight ? `w:${m.weight}` : '', activeClaims > 0 ? `${activeClaims} active` : ''].filter(Boolean);
      const metaLine = truncateVisual(metaItems.join(' · '), 25);
      const idLabel = isCrux ? `${m.id} ★` : m.id;

      parts.push(`
        <g class="svg-node ${isSel ? 'selected' : ''}" data-node-id="${esc(m.id)}">
          ${isFrontier && !isDone ? `<rect x="${p.x - 3}" y="${p.y - 3}" width="${p.w + 6}" height="${p.h + 6}" rx="13" fill="none" stroke="#38bdf8" stroke-opacity="0.32" stroke-width="2" />` : ''}
          <rect class="node-rect" x="${p.x}" y="${p.y}" width="${p.w}" height="${p.h}" rx="11" fill="${fill}" stroke="${stroke}" stroke-dasharray="${isBp ? '4 2' : '0'}" stroke-width="${isSel ? 2.6 : 1.7}" />
          <text x="${p.x + 11}" y="${p.y + 21}" fill="${isCrux ? '#fbbf24' : '#f8fafc'}" font-size="13" font-weight="800" font-family="ui-monospace, monospace">${esc(idLabel)}</text>
          <rect x="${p.x + p.w - 82}" y="${p.y + 8}" width="72" height="18" rx="9" fill="${badgeFill}" />
          <text x="${p.x + p.w - 46}" y="${p.y + 20.5}" text-anchor="middle" fill="${badgeText}" font-size="9.5" font-weight="700" font-family="ui-monospace, monospace">${esc(badgeLabel)}</text>
          <text x="${p.x + 11}" y="${p.y + 42}" fill="#e2e8f0" font-size="11" font-weight="600">${esc(titleShort)}</text>
          <text x="${p.x + 11}" y="${p.y + 60}" fill="${activeClaims > 0 ? '#38bdf8' : '#94a3b8'}" font-size="10" font-family="ui-monospace, monospace">${esc(metaLine || 'OPEN')}</text>
        </g>
      `);
    });

    subgoals.forEach((sg) => {
      const p = positions.get(sg.id);
      if (!p) return;
      const isSel = state.selectedNodeId === sg.id;
      const isRef = String(sg.status || '').toUpperCase() === 'REFUTED';
      const needsReplan = state.viewMode === 'v2' && sg.hub_override && sg.hub_override.status_override === 'NEEDS_REPLAN';
      const isCrux = Boolean(sg.is_crux);
      const activeClaims = Number(sg.hub_active_claims || 0);
      const hasNested = (sg.reductions || []).length > 0;
      const stroke = isSel ? '#ffffff' : (isRef || needsReplan) ? '#f87171' : isCrux ? '#fbbf24' : hasNested ? '#38bdf8' : '#a78bfa';
      const fill = (isRef || needsReplan) ? '#241118' : '#14132b';
      const titleShort = truncateVisual((state.lang === 'zh' && sg.title_zh) ? sg.title_zh : sg.title, 23);
      const rightTag = isRef ? 'REFUTED' : needsReplan ? '⚠ REPLAN' : `${sg.tier || 'L2'}${activeClaims ? ' · ' + activeClaims + 'act' : ' · w:' + (sg.weight ?? 1)}`;

      parts.push(`
        <g class="svg-node ${isSel ? 'selected' : ''}" data-node-id="${esc(sg.id)}">
          <rect class="node-rect" x="${p.x}" y="${p.y}" width="${p.w}" height="${p.h}" rx="9" fill="${fill}" stroke="${stroke}" stroke-dasharray="${hasNested || isCrux ? '0' : '4 2'}" stroke-width="${isSel ? 2.4 : 1.45}" />
          <text x="${p.x + 10}" y="${p.y + 18}" fill="${isRef ? '#f87171' : isCrux ? '#fbbf24' : '#c4b5fd'}" font-size="11.5" font-weight="800" font-family="ui-monospace, monospace">${esc(isCrux ? sg.id + ' ★' : sg.id)}</text>
          <text x="${p.x + p.w - 10}" y="${p.y + 18}" text-anchor="end" fill="${isRef ? '#f87171' : activeClaims ? '#38bdf8' : '#94a3b8'}" font-size="9.2" font-family="ui-monospace, monospace">${esc(rightTag)}</text>
          <text x="${p.x + 10}" y="${p.y + 39}" fill="${isRef ? '#fca5a5' : '#e2e8f0'}" font-size="10.8" font-weight="600">${esc(titleShort)}</text>
        </g>
      `);
    });

    svg.innerHTML = parts.join('');
    svg.querySelectorAll('.svg-node').forEach((g) => {
      g.addEventListener('click', () => {
        state.selectedNodeId = g.getAttribute('data-node-id');
        renderBlueprintPanel();
      });
    });
  }

  function renderInspector(track) {
    const el = document.getElementById('node-inspector');
    if (!track) return;
    const allNodes = [...(track.milestones || []), ...(track.subgoals || [])];
    let node = allNodes.find((n) => n.id === state.selectedNodeId) || (track.milestones || [])[0];
    if (!node) { el.innerHTML = `<div class="muted center">No node selected.</div>`; return; }
    state.selectedNodeId = node.id;

    const isSubgoal = Boolean(node.parent_id);
    const st = String(node.status || 'OPEN').toUpperCase();
    const isFrontier = !isSubgoal && ((track.analytics && track.analytics.unlocked_frontier) || []).includes(node.id);
    const title = (state.lang === 'zh' && node.title_zh) ? node.title_zh : node.title;
    const summary = (state.lang === 'zh' && node.math_summary_zh) ? node.math_summary_zh : (node.math_summary || '');
    const auditNote = (state.lang === 'zh' && node.audit_note_zh) ? node.audit_note_zh : (node.audit_note || '');
    const routes = getVisibleRoutes(node);
    const activeClaims = state.viewMode === 'v2' ? Number(node.hub_active_claims || 0) : 0;

    const statusBadge =
      st === 'DONE' ? `<span class="badge-green">✓ VERIFIED DONE</span>`
      : st === 'REFUTED' ? `<span class="badge-red">⊘ REFUTED (GATE 2)</span>`
      : isFrontier ? `<span class="badge-blue">● UNLOCKED FRONTIER</span>`
      : st === 'PROPOSED' ? `<span class="badge-purple">◇ AND-OR SUBGOAL</span>`
      : `<span class="badge-muted">${esc(st)}</span>`;

    const ev = node.lean_evidence || {};
    const specSnippets = ev.spec_snippets || [];
    const proofSnippets = ev.proof_snippets || [];
    const specCodeBlock = specSnippets.length
      ? specSnippets.map((s) => `<div class="muted-sm mono" style="margin-bottom:4px;">${esc(s.file)}:${s.start_line}-${s.end_line}</div><pre class="code-block">${esc(s.snippet)}</pre>`).join('')
      : node.lean_sketch
      ? `<div class="muted-sm mono" style="margin-bottom:4px;">Lean Sketch (${esc(node.target_prop || '')})</div><pre class="code-block">${esc(node.lean_sketch)}</pre>`
      : `<div class="muted-sm mono">${esc(node.target_prop || (node.bindings && node.bindings[0] && node.bindings[0].target_prop) || '—')}</div>`;

    const proofCodeBlock = proofSnippets.length
      ? `<div class="insp-section"><div class="insp-label">${state.lang === 'zh' ? '已验真 Lean 证明源码 (Live Repo)' : 'Verified Proof Source'}</div>${proofSnippets.map((p) => `<div class="muted-sm mono" style="margin-bottom:4px;">${esc(p.file)}:${p.start_line}-${p.end_line} · ${p.line_count} lines</div><pre class="code-block">${esc(p.snippet)}</pre>`).join('')}</div>`
      : '';

    const claimCmd = `python3 client-kit/arena_client.py next --track ${track.id} --tier ${node.tier || 'L2'} --claim`;
    const syncCmd = `python3 client-kit/arena_client.py sync --track ${track.id} --out ./shared_pool`;

    el.innerHTML = `
      <div class="insp-head">
        <div class="insp-badges">
          <span class="badge-blue">${esc(track.code)} · ${esc(node.id)}</span>
          ${statusBadge}
          ${node.allow_disproof ? `<span class="badge-purple">⇄ ALLOW DISPROOF</span>` : ''}
          ${node.dominates_all ? `<span class="badge-amber">👑 FRONTIER DOMINANCE</span>` : ''}
          ${node.hub_override ? `<span class="${node.hub_override.status_override === 'NEEDS_REPLAN' ? 'badge-red' : 'badge-amber'}">⚠ ${esc(node.hub_override.status_override)}</span>` : ''}
          ${node.is_crux ? `<span class="badge-amber">★ CRUX</span>` : ''}
          ${node.tier ? `<span class="badge-purple">${esc(node.tier)}</span>` : ''}
          ${activeClaims ? `<span class="badge-blue">${activeClaims} active</span>` : ''}
        </div>
        <h3 class="insp-title">${esc(fmtMath(title))}</h3>
        <div class="insp-sub mono">${esc(node.file || '')} ${node.paper_ref ? `· ${esc(node.paper_ref)}` : ''}</div>
      </div>

      ${node.disproof_decl ? `<div class="audit-callout" style="border-color:rgba(167,139,250,0.45);margin-bottom:8px;"><span>⇄</span><span><strong>${state.lang === 'zh' ? '反例证伪等额赏金声明：' : 'Equal Disproof Declaration: '}</strong><code class="mono">${esc(node.disproof_decl)}</code></span></div>` : ''}
      ${node.hub_override ? `<div class="audit-callout" style="border-color:rgba(248,113,113,0.45);background:rgba(248,113,113,0.08);margin-bottom:8px;"><span>⚠</span><span><strong>2-Stage Adaptive Replan:</strong> ${esc(node.hub_override.reason || '')}</span></div>` : ''}

      ${summary ? `<p style="font-size:13px;color:#cbd5e1;">${esc(summary)}</p>` : ''}
      ${auditNote ? `<div class="audit-callout"><span>💡</span><span>${esc(auditNote)}</span></div>` : ''}

      <div class="insp-section">
        <div class="insp-label">${state.lang === 'zh' ? '目标 Lean 声明（冻结 Spec.lean）' : 'Target Lean Declaration (Frozen Spec.lean)'}</div>
        ${specCodeBlock}
      </div>

      ${proofCodeBlock}

      ${routes.length ? `<div class="insp-section"><div class="insp-label">AND-OR Routes (${routes.length})</div>${routes.map((r) => `
        <div class="route-box">
          <div style="display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;">
            <strong style="font-size:12.5px;">${esc((state.lang === 'zh' && r.label_zh) ? r.label_zh : (r.label || r.route_id))}</strong>
            <span class="${r.branch_state === 'REFUTED' ? 'badge-red' : 'badge-purple'}">${esc(r.branch_state || r.status || 'PROPOSED')}</span>
          </div>
          ${(r.target_obstructions || []).length ? `<div class="muted-sm mono" style="margin-top:3px;">Bypasses: ${esc(r.target_obstructions.join(', '))}</div>` : ''}
        </div>`).join('')}</div>` : ''}

      <div class="insp-section">
        <div class="insp-label">${state.lang === 'zh' ? 'Playground 客户端协作命令' : 'Playground Client Commands'}</div>
        <div class="cmd-row"><code>${esc(syncCmd)}</code><button class="copy-btn" data-copy="${esc(syncCmd)}" type="button">Copy</button></div>
        <div class="cmd-row"><code>${esc(claimCmd)}</code><button class="copy-btn" data-copy="${esc(claimCmd)}" type="button">Copy</button></div>
      </div>
    `;
    el.querySelectorAll('.copy-btn').forEach((btn) => btn.addEventListener('click', () => copyText(btn.getAttribute('data-copy'))));
  }

  function renderRoutesAndProposals(track) {
    const routesEl = document.getElementById('routes-explorer');
    const regEl = document.getElementById('regressions-and-proposals');
    const countBadge = document.getElementById('routes-count-badge');
    const subMap = new Map((track.subgoals || []).map((s) => [s.id, s]));
    const groups = [];
    let totalRoutes = 0;

    (track.milestones || []).forEach((m) => {
      const rts = getVisibleRoutes(m);
      if (!rts.length) return;
      totalRoutes += rts.length;
      const routeHtml = rts.map((r) => {
        const isRef = r.branch_state === 'REFUTED';
        const childrenHtml = (r.children || []).map((cProp, idx) => {
          const cid = (r.child_ids && r.child_ids[idx]) || null;
          const sg = cid ? subMap.get(cid) : null;
          const nested = sg ? getVisibleRoutes(sg) : [];
          totalRoutes += nested.length;
          return `
            <div class="subgoal-chip ${nested.length ? 'nested' : ''}" data-jump="${esc(cid || m.id)}" style="${isRef ? 'border-color:rgba(248,113,113,0.45);' : ''}">
              <div style="display:flex;justify-content:space-between;gap:6px;">
                <strong class="mono" style="font-size:12px;color:${isRef ? '#f87171' : (sg && sg.is_crux ? '#fbbf24' : '#c4b5fd')};">${esc(cid || `Sub ${idx + 1}`)}${sg && sg.is_crux ? ' ★' : ''}</strong>
                ${sg ? `<span class="muted-sm mono">${esc(sg.tier || 'L2')} · w:${sg.weight ?? 1}</span>` : ''}
              </div>
              <div style="font-size:12px;margin-top:3px;">${esc(sg ? ((state.lang === 'zh' && sg.title_zh) ? sg.title_zh : sg.title) : cProp)}</div>
              ${nested.map((nr) => `<div style="margin-top:6px;padding-top:6px;border-top:1px dashed rgba(56,189,248,0.35);"><div style="font-size:11px;color:#38bdf8;font-weight:700;">↳ L2: ${esc((state.lang === 'zh' && nr.label_zh) ? nr.label_zh : nr.decl)}</div><div style="display:flex;gap:5px;flex-wrap:wrap;margin-top:4px;">${(nr.child_ids || []).map((nid) => `<span class="badge-blue" data-jump="${esc(nid)}" style="cursor:pointer;">${esc(nid)}</span>`).join('')}</div></div>`).join('')}
            </div>`;
        }).join('');
        return `
          <div class="route-box" style="${isRef ? 'border-color:rgba(248,113,113,0.4);background:rgba(248,113,113,0.06);' : ''}">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
              <div>
                <span class="${isRef ? 'badge-red' : 'badge-blue'}">${isRef ? 'REFUTED' : 'OR'}</span>
                <strong style="font-size:13px;margin-left:5px;">${esc((state.lang === 'zh' && r.label_zh) ? r.label_zh : (r.label || r.route_id))}</strong>
              </div>
              <div style="display:flex;gap:5px;flex-wrap:wrap;">
                ${r.paradigm_axis ? `<span class="badge-muted">${esc(r.paradigm_axis.x)}</span>` : ''}
                ${(r.target_obstructions || []).map((o) => `<span class="badge-amber">${esc(o)}</span>`).join('')}
              </div>
            </div>
            ${(r.notes_zh || r.notes) ? `<p class="muted-sm" style="margin-top:4px;">${esc(state.lang === 'zh' ? (r.notes_zh || r.notes) : (r.notes || r.notes_zh))}</p>` : ''}
            <div class="route-children">${childrenHtml}</div>
          </div>`;
      }).join('');

      groups.push(`<div class="route-group"><div class="route-group-head"><div><span class="badge-muted">${esc(m.id)}</span><strong style="margin-left:6px;font-size:13.5px;">${esc((state.lang === 'zh' && m.title_zh) ? m.title_zh : m.title)}</strong></div><span class="muted-sm mono">${rts.length} OR route(s)</span></div>${routeHtml}</div>`);
    });

    countBadge.textContent = `${totalRoutes} routes`;
    routesEl.innerHTML = groups.length ? groups.join('') : `<div class="muted-sm" style="padding:18px 6px;">Switch to Live + Mesh v2 to view AND-OR routes.</div>`;
    routesEl.querySelectorAll('[data-jump]').forEach((el) => el.addEventListener('click', (e) => { e.stopPropagation(); state.selectedNodeId = el.getAttribute('data-jump'); renderBlueprintPanel(); }));

    const regs = state.viewMode === 'live' ? [] : (track.boundary_regressions || []);
    const props = state.viewMode === 'live' ? [] : (track.stage_proposals || []);
    const l4s = state.viewMode === 'live' ? [] : (track.l4_tasks || []);
    const regHtml = regs.length ? `<div class="insp-label">${state.lang === 'zh' ? '审题反例与边界回归' : 'Spec Boundary Regressions'}</div>` + regs.map((rg) => `<div class="reg-item"><div style="display:flex;justify-content:space-between;gap:6px;margin-bottom:4px;"><strong class="mono">${esc(rg.id)} · ${esc(rg.parameters || '')}</strong><span class="${rg.expected === 'counterexample' ? 'badge-red' : rg.expected === 'boundary' ? 'badge-amber' : 'badge-green'}">${esc(rg.expected)}</span></div><div style="color:#cbd5e1;">${esc(rg.summary)}</div></div>`).join('') : '';
    const l4Html = l4s.length ? `<div class="insp-label" style="margin-top:14px;">${state.lang === 'zh' ? 'L4 反例证书 / 精简证明 / 新路线侦察槽位' : 'L4 Certificates / Compact Proofs'}</div>` + l4s.map((x) => `<div class="prop-item"><div style="display:flex;justify-content:space-between;gap:6px;margin-bottom:3px;"><strong class="mono">${esc(x.id)}</strong><span class="badge-purple">L4 · w:${x.weight} · cap:${x.max_concurrent_claims}</span></div><div style="font-weight:600;">${esc((state.lang === 'zh' && x.title_zh) ? x.title_zh : x.title)}</div></div>`).join('') : '';
    const propHtml = props.length ? `<div class="insp-label" style="margin-top:14px;">${state.lang === 'zh' ? 'Stage 2 审题 PR 提案' : 'Stage 2 Spec Proposals'}</div>` + props.map((pr) => `<div class="prop-item"><div style="display:flex;justify-content:space-between;gap:6px;margin-bottom:4px;"><strong class="mono">${esc(pr.id)}</strong><span class="badge-amber">${esc(pr.difficulty)}</span></div><div style="font-weight:600;margin-bottom:3px;">${esc((state.lang === 'zh' && pr.title_zh) ? pr.title_zh : pr.title)}</div><div class="muted-sm">${esc(pr.summary)}</div></div>`).join('') : '';
    regEl.innerHTML = regHtml + l4Html + propHtml || `<div class="muted-sm" style="padding:18px 6px;">Switch to Live + Mesh v2 to view regressions & proposals.</div>`;
  }

  function renderBlueprintPanel() {
    renderTrackTabsInto('track-tabs');
    const track = getActiveTrack();
    if (!track) return;
    const isZh = state.lang === 'zh';
    const mc = track.milestone_counts || { done: 0, total: 0 };
    const pct = mc.total ? Math.round((mc.done / mc.total) * 100) : 0;
    const audit = track.track_audit || {};
    const auditText = isZh ? audit.summary_zh : audit.summary_en;

    document.getElementById('track-header-card').innerHTML = `
      <div class="th-top">
        <div>
          <div style="display:flex;gap:7px;flex-wrap:wrap;">
            <span class="${track.tier === 'calibration' ? 'badge-purple' : 'badge-blue'}">${esc(track.code)} · ${esc(isZh ? track.tier_label_zh : track.tier_label_en)}</span>
            <span class="badge-muted">${esc(track.lean_toolchain || 'Blueprint')}</span>
            ${track.id === 't3-apn-walsh' ? `<span class="badge-purple">WITNESS.JSON · ZERO-FLOAT FWHT</span>` : ''}
            ${(track.milestones || []).some((m) => m.allow_disproof) ? `<span class="badge-purple">⇄ ALLOW DISPROOF</span>` : ''}
            ${(track.milestones || []).some((m) => m.dominates_all) ? `<span class="badge-amber">👑 FRONTIER DOMINANCE</span>` : ''}
            <span class="badge-green">Bindings: ${esc((track.v2_validation && track.v2_validation.bindings_hash) || '—')} ✓</span>
            ${state.viewMode === 'v2' ? `<span class="badge-blue">${track.analytics.concurrent_slots || 0} concurrent slots</span>` : ''}
          </div>
          <h3 class="th-title">${esc(fmtMath(isZh ? track.title_zh : track.title_en))}</h3>
          <p class="th-sub">${esc(fmtMath(isZh ? track.subtitle_zh : track.subtitle_en))}</p>
        </div>
        <div class="th-right">
          <div class="prog-wrap">
            <div class="prog-label"><span>${isZh ? '严格验真' : 'Verified'}: ${mc.done}/${mc.total} (${pct}%)</span><span>${isZh ? '加权' : 'Wt'}: ${Math.round(((track.analytics && track.analytics.weighted_progress) || 0) * 100)}%</span></div>
            <div class="prog-bar"><div class="prog-fill" style="width:${pct}%"></div></div>
          </div>
          <div style="display:flex;gap:7px;flex-wrap:wrap;align-items:center;">
            ${track.repo_url ? renderCiPill(track.main_ci) : `<span class="badge-purple">${track.id === 't3-apn-walsh' ? 'EXACT PYTHON FWHT' : 'CRYPTO BLUEPRINT'}</span>`}
            ${track.playground_url ? `<a class="badge-blue" href="${esc(track.playground_url)}" target="_blank" rel="noopener">Playground ↗</a>` : ''}
            ${track.repo_url ? `<a class="badge-muted" href="${esc(track.repo_url)}" target="_blank" rel="noopener">Repo ↗</a>` : ''}
          </div>
        </div>
      </div>
      ${state.viewMode === 'v2' && auditText ? `<div class="audit-callout"><span>🔍</span><span><strong>${isZh ? '拆题与障碍审视：' : 'Decomposition & Obstruction Audit: '}</strong>${esc(auditText)}</span></div>` : ''}
    `;

    renderBlueprintDag(track);
    renderInspector(track);
    renderRoutesAndProposals(track);
  }

  /* ======================== TAB 2: OBSTRUCTIONS & HYPOTHESIS COVERAGE ======================== */
  function renderObstructionsPanel() {
    renderTrackTabsInto('obs-track-tabs');
    const track = getActiveTrack();
    if (!track) return;
    const isZh = state.lang === 'zh';
    const omap = track.obstruction_map;
    const hub = (state.data && state.data.hub) || {};
    const proposals = (hub.proposals || []).filter((p) => p.track_id === track.id);

    const hmEl = document.getElementById('hypothesis-matrix');
    const obsEl = document.getElementById('obstructions-list');
    const gateEl = document.getElementById('gate-decisions-list');

    if (!omap) {
      document.getElementById('hm-axes-label').textContent = 'Blueprint Preview';
      hmEl.innerHTML = `<div class="muted-sm" style="padding:10px 4px;">${isZh ? `赛道 ${track.code} (${track.id}) 尚处于蓝图阶段，待正式开放仓库后由 Phase 0 obstruction_miner 自动生成可执行障碍矩阵。` : `Track ${track.code} (${track.id}) is a preview blueprint track; Phase 0 obstruction map will be auto-mined upon launch.`}</div>`;
      document.getElementById('obs-count-badge').textContent = '0 mined';
      obsEl.innerHTML = `<div class="muted-sm">No Phase 0 obstructions mined for blueprint track ${esc(track.code)} yet.</div>`;
    } else {
      const axes = omap.hypothesis_axes || {};
      const xs = (axes.x_axis && axes.x_axis.values) || [];
      const ys = (axes.y_axis && axes.y_axis.values) || [];
      document.getElementById('hm-axes-label').textContent = `${isZh ? axes.x_axis.name_zh : axes.x_axis.name} × ${isZh ? axes.y_axis.name_zh : axes.y_axis.name}`;

      const cellMap = new Map();
      (axes.cells || []).forEach((c) => cellMap.set(`${c.x}||${c.y}`, c));

      const cellActivity = new Map();
      proposals.forEach((p) => {
        const k = `${p.paradigm_x}||${p.paradigm_y}`;
        if (!cellActivity.has(k)) cellActivity.set(k, { admit: 0, reject: 0 });
        if (p.verdict === 'ADMIT') cellActivity.get(k).admit += 1;
        else cellActivity.get(k).reject += 1;
      });

      hmEl.innerHTML = `
        <table class="hm-table">
          <thead>
            <tr>
              <th>${esc(isZh ? axes.y_axis.name_zh : axes.y_axis.name)} \\ ${esc(isZh ? axes.x_axis.name_zh : axes.x_axis.name)}</th>
              ${xs.map((x) => `<th>${esc(x)}</th>`).join('')}
            </tr>
          </thead>
          <tbody>
            ${ys.map((y) => `
              <tr>
                <th style="white-space:nowrap;">${esc(y)}</th>
                ${xs.map((x) => {
                  const k = `${x}||${y}`;
                  const c = cellMap.get(k);
                  const act = cellActivity.get(k) || { admit: 0, reject: 0 };
                  if (!c) {
                    return `<td class="hm-cell empty"><div class="mono" style="font-size:11px;">UNEXPLORED</div><div class="muted-sm">${isZh ? '空白高新颖象限（可提新 OR 路线）' : 'Unexplored quadrant'}</div></td>`;
                  }
                  const cls = c.known_dead_end ? 'dead' : c.novelty_priority === 'frontier' ? 'frontier' : c.novelty_priority === 'high' ? 'high' : '';
                  const badge = c.known_dead_end
                    ? `<span class="badge-red">⊘ DEAD END</span>`
                    : c.novelty_priority === 'frontier'
                    ? `<span class="badge-purple">★ FRONTIER</span>`
                    : c.novelty_priority === 'high'
                    ? `<span class="badge-blue">HIGH NOVELTY</span>`
                    : `<span class="badge-muted">${esc(c.novelty_priority)}</span>`;
                  return `
                    <td class="hm-cell ${cls}">
                      <div style="display:flex;justify-content:space-between;gap:5px;margin-bottom:5px;flex-wrap:wrap;">
                        <span class="mono" style="font-size:11px;font-weight:700;">${esc(c.cell_id)}</span>
                        ${badge}
                      </div>
                      <div style="font-weight:600;font-size:12.5px;margin-bottom:5px;">${esc(isZh ? (c.label_zh || c.label) : c.label)}</div>
                      <div class="muted-sm mono">Gate: ${act.admit} ADMIT · ${act.reject} REJECT</div>
                    </td>`;
                }).join('')}
              </tr>`).join('')}
          </tbody>
        </table>
      `;

      const obsList = omap.obstructions || [];
      document.getElementById('obs-count-badge').textContent = `${obsList.length} verified`;
      obsEl.innerHTML = obsList.map((o) => {
        const w = o.executable_witness || {};
        return `
          <div class="obs-card ${esc(o.severity)}">
            <div style="display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;margin-bottom:6px;">
              <div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center;">
                <span class="badge-amber">${esc(o.obs_id)}</span>
                <span class="badge-green">${w.verified ? '✓ EXECUTABLE VERIFIED' : 'UNVERIFIED'}</span>
                ${(o.target_nodes || []).map((n) => `<span class="badge-muted">${esc(n)}</span>`).join('')}
              </div>
              <span class="badge-purple">${esc(o.severity)}</span>
            </div>
            <h3 style="font-size:14px;margin-bottom:6px;">${esc(isZh ? (o.title_zh || o.title) : o.title)}</h3>
            <div class="muted-sm"><strong>${isZh ? '撞墙常规思路：' : 'Naive Trap: '}</strong>${esc(isZh ? (o.naive_approach_zh || o.naive_approach) : o.naive_approach)}</div>
            <div class="muted-sm" style="margin-top:4px;"><strong>${isZh ? '失效机理：' : 'Failure Mechanism: '}</strong>${esc(isZh ? (o.failure_mechanism_zh || o.failure_mechanism) : o.failure_mechanism)}</div>
            <div class="muted-sm" style="margin-top:4px;color:#34d399;"><strong>${isZh ? '绕过硬要求：' : 'Bypass Requirement: '}</strong>${esc(isZh ? (o.bypass_requirement_zh || o.bypass_requirement) : o.bypass_requirement)}</div>
            <div class="audit-callout" style="margin-top:8px;"><span>🧪</span><span class="mono" style="font-size:11.5px;">${esc(w.summary || '')}</span></div>
            ${w.repro_command ? `<div class="cmd-row" style="margin-top:7px;"><code>${esc(w.repro_command)}</code><button class="copy-btn" data-copy="${esc(w.repro_command)}" type="button">Copy</button></div>` : ''}
          </div>`;
      }).join('');
      obsEl.querySelectorAll('.copy-btn').forEach((b) => b.addEventListener('click', () => copyText(b.getAttribute('data-copy'))));
    }

    // Gate 1-4 Decisions Log across all tracks (highlight current track first)
    const allProps = hub.proposals || [];
    const killEvents = (hub.events || []).filter((e) => e.kind === 'KILL_GATE' || e.kind === 'KILL_BOUNTY');
    document.getElementById('gate-summary-badge').textContent = `${allProps.filter((p) => p.verdict === 'ADMIT').length} ADMIT · ${allProps.filter((p) => p.verdict === 'REJECT').length} REJECT`;

    const propCards = allProps.map((p) => {
      const ok = p.verdict === 'ADMIT';
      const blockers = (p.gate_report && p.gate_report.blockers) || [];
      return `
        <div class="feed-item" style="border-left:3px solid ${ok ? '#34d399' : '#f87171'};">
          <div class="feed-top">
            <div><span class="badge-blue">${esc(p.track_id)} · ${esc(p.parent_node_id)}</span> <strong class="mono" style="margin-left:5px;">${esc(p.route_id)}</strong></div>
            <span class="${ok ? 'badge-green' : 'badge-red'}">${ok ? '✓ GATE ADMIT' : '✕ GATE REJECT'}</span>
          </div>
          <div class="muted-sm">${esc(p.bypass_mechanism || '')}</div>
          ${blockers.length ? `<div class="muted-sm" style="color:#fca5a5;margin-top:4px;">${esc(blockers[0])}</div>` : `<div class="muted-sm" style="color:#34d399;margin-top:4px;">Crux: ${esc(p.crux_claim || '')} · Novelty ${p.novelty_score}</div>`}
          <div class="feed-meta" style="margin-top:5px;"><span>@${esc(p.proposer)}</span><span>${esc(p.paradigm_x)} × ${esc(p.paradigm_y)}</span></div>
        </div>`;
    });

    const killCards = killEvents.slice(0, 8).map((ev) => `
      <div class="feed-item" style="border-left:3px solid #fbbf24;">
        <div class="feed-top">
          <span class="badge-amber">${esc(ev.kind)}</span>
          <span class="muted-sm mono">${fmtTime(ev.ts)}</span>
        </div>
        <div style="font-size:12.5px;font-weight:600;">${esc(ev.summary)}</div>
      </div>
    `);

    gateEl.innerHTML = [...propCards, ...killCards].join('') || `<div class="muted-sm">No Gate 1–4 decisions logged yet.</div>`;

    // Zero-LLM Metacognition Signals & 2-Stage Adaptive Replanning
    const mc = hub.metacognition || { signals: [], total_signals: 0 };
    const mcSignals = state.viewMode === 'live' ? [] : (mc.signals || []);
    const mcBadge = document.getElementById('metacog-count-badge');
    const mcEl = document.getElementById('metacognition-list');
    if (mcBadge) mcBadge.textContent = `${mcSignals.length} signal(s)`;
    if (mcEl) {
      mcEl.innerHTML = mcSignals.length
        ? mcSignals.map((s) => `
            <div class="feed-item" style="border-left:3px solid ${s.severity === 'critical' ? '#f87171' : '#fbbf24'};">
              <div class="feed-top">
                <div><span class="${s.severity === 'critical' ? 'badge-red' : 'badge-amber'}">${esc(s.signal)}</span> <span class="badge-blue">${esc(s.track_id)} · ${esc(s.node_id)}</span></div>
                ${s.status_override ? `<span class="badge-red">${esc(s.status_override)}</span>` : ''}
              </div>
              <div style="font-size:12.5px;margin-top:4px;color:#e2e8f0;">${esc(s.detail || '')}</div>
            </div>`).join('')
        : `<div class="muted-sm">${state.viewMode === 'live' ? 'Switch to Live + Mesh v2.1 to inspect Zero-LLM Metacognition signals.' : 'No active stall or replan signals.'}</div>`;
    }

    // Structured Negative Cache Inspector (Trust Boundary Separation)
    const negs = state.viewMode === 'live' ? [] : (hub.negative_cache || []);
    const ncBadge = document.getElementById('negcache-count-badge');
    const ncEl = document.getElementById('negative-cache-list');
    if (ncBadge) ncBadge.textContent = `${negs.length} entries`;
    if (ncEl) {
      ncEl.innerHTML = negs.length
        ? negs.slice(0, 12).map((n) => `
            <div class="feed-item">
              <div class="feed-top">
                <div><span class="badge-blue">${esc(n.track_id)} · ${esc(n.node_id)}</span> <span class="badge-red">${esc(n.failure_class)}</span> <span class="badge-purple">${esc(n.model_family)}</span></div>
                <span class="muted-sm mono">@${esc(n.member)} · ${Math.round((n.compile_ms || 0) / 1000)}s</span>
              </div>
              <div class="muted-sm mono">strategy: ${esc(n.strategy_fingerprint)}</div>
              ${n.compiler_verified ? `<div class="compiler-err-box">${esc(n.compiler_verified)}</div>` : ''}
              ${n.agent_hypothesis ? `<div class="spotlight-box"><span class="badge-amber" style="margin-right:6px;">untrusted_peer</span>${esc(n.agent_hypothesis)}</div>` : ''}
            </div>`).join('')
        : `<div class="muted-sm">${state.viewMode === 'live' ? 'Switch to Live + Mesh v2.1 to inspect negative_cache.' : 'No negative_cache entries yet.'}</div>`;
    }
  }

  /* ======================== TAB 3: 70-80 COLLAB & SHARED POOL ======================== */
  function renderCollabPanel() {
    const tracks = (state.data && state.data.tracks) || [];
    const hub = (state.data && state.data.hub) || {};
    const lemmas = (hub.verified_lemmas || []).filter((lm) => {
      if (state.viewMode === 'live' && lm.origin !== 'live') return false;
      const q = (state.lemmaQuery || '').trim().toLowerCase();
      if (!q) return true;
      return lm.decl.toLowerCase().includes(q) || lm.author.toLowerCase().includes(q) || lm.node_id.toLowerCase().includes(q) || lm.track_id.toLowerCase().includes(q);
    });

    const poolEl = document.getElementById('shared-pool-list');
    poolEl.innerHTML = lemmas.slice(0, 18).map((lm) => `
      <div class="pool-card">
        <div style="display:flex;justify-content:space-between;gap:5px;flex-wrap:wrap;margin-bottom:5px;">
          <span class="badge-blue">${esc(lm.track_id)} · ${esc(lm.node_id)}</span>
          <span class="${lm.origin === 'live' ? 'badge-green' : 'badge-purple'}">${lm.origin === 'live' ? 'LIVE REPO' : 'SHARED POOL'}</span>
        </div>
        <div class="mono" style="font-size:12px;font-weight:700;color:#34d399;word-break:break-all;">${esc(lm.decl.split('.').slice(-1)[0])}</div>
        <div class="muted-sm" style="margin-top:3px;">${esc(truncateVisual(lm.type_sig || '', 55))}</div>
        <div class="feed-meta" style="margin-top:6px;">
          <span>@${esc(lm.author)}</span>
          ${lm.model ? `<span>${esc(lm.model)}</span>` : ''}
          ${(lm.citations || []).length ? `<span style="color:#fbbf24;">cites ${lm.citations.length}</span>` : ''}
        </div>
      </div>
    `).join('') || `<div class="muted-sm">No matching shared lemmas.</div>`;

    // Active leases radar
    const leases = state.viewMode === 'live' ? [] : (hub.active_leases || []);
    document.getElementById('active-leases-badge').textContent = `${leases.length} active leases`;
    document.getElementById('active-leases-list').innerHTML = leases.length
      ? leases.slice(0, 24).map((ls) => `
          <div class="feed-item">
            <div class="feed-top">
              <div><span class="badge-blue">${esc(ls.track_id)} · ${esc(ls.node_id)}</span> <span class="badge-purple">${esc(ls.tier)}</span></div>
              <span class="badge-green">● ACTIVE</span>
            </div>
            <div class="muted-sm mono" style="margin-top:3px;">${esc(ls.file_path || '')}</div>
            <div class="feed-meta" style="margin-top:4px;"><span>@${esc(ls.agent)}</span><span>${esc(ls.model || '')}</span><span>exp ${fmtTime(ls.expires_at).slice(11, 16)} UTC</span></div>
          </div>`).join('')
      : `<div class="muted-sm">No active hub leases in Live Only mode.</div>`;

    // Provenance (Live repo + Hub cross-student citations)
    const provRows = [];
    tracks.forEach((tr) => {
      ((tr.provenance && tr.provenance.live_edges) || []).forEach((e) => {
        provRows.push(`<div class="prov-row"><div><span class="badge-muted">${esc(tr.code)}</span> <span class="mono" style="color:#34d399;">${esc(e.from_decl.split('.').slice(-1)[0])}</span> <span class="accent-amber">──▶</span> <span class="mono" style="color:#38bdf8;">${esc(e.to_decl.split('.').slice(-1)[0])}</span></div><span class="badge-green">LIVE REF</span></div>`);
      });
    });
    if (state.viewMode === 'v2') {
      lemmas.filter((l) => (l.citations || []).length > 0).slice(0, 14).forEach((l) => {
        l.citations.forEach((c) => {
          provRows.push(`<div class="prov-row"><div><span class="badge-muted">${esc(l.track_id)}</span> <span class="mono" style="color:#34d399;">${esc(c.split('.').slice(-1)[0])}</span> <span class="accent-amber">──▶</span> <span class="mono" style="color:#38bdf8;">${esc(l.decl.split('.').slice(-1)[0])}</span> <span class="muted">(@${esc(l.author)})</span></div><span class="badge-purple">PEER CITE +15</span></div>`);
        });
      });
    }
    document.getElementById('provenance-panel').innerHTML = provRows.slice(0, 22).join('') || `<div class="muted-sm">No provenance links.</div>`;

    // L3 Closed Micro-Hole Skeletons Pool
    const holes = state.viewMode === 'live' ? [] : (hub.skeleton_holes || []);
    const skBadge = document.getElementById('skeleton-count-badge');
    const skEl = document.getElementById('skeleton-holes-grid');
    if (skBadge) skBadge.textContent = `${holes.filter((h) => h.status === 'OPEN').length} open / ${holes.length} total`;
    if (skEl) {
      skEl.innerHTML = holes.length
        ? holes.slice(0, 12).map((h) => `
            <div class="pool-card">
              <div style="display:flex;justify-content:space-between;gap:5px;flex-wrap:wrap;margin-bottom:5px;">
                <span class="badge-blue">${esc(h.track_id)} · ${esc(h.parent_node_id)}</span>
                <span class="${h.status === 'CLOSED' ? 'badge-green' : h.kept_by_author ? 'badge-amber' : 'badge-purple'}">${h.status === 'CLOSED' ? '✓ CLOSED' : h.kept_by_author ? '★ KEPT L3' : esc(h.tier || 'L1') + ' CHORE'}</span>
              </div>
              <div class="mono" style="font-size:12px;font-weight:700;color:#c4b5fd;">${esc(h.hole_name)} <span class="muted">(${esc(h.hole_id)})</span></div>
              <div class="muted-sm mono" style="margin-top:4px;word-break:break-word;">${esc(truncateVisual(h.closed_prop || '', 72))}</div>
              <div class="feed-meta" style="margin-top:6px;"><span>by @${esc(h.author)} (${esc(h.model_family || '')})</span><span>w:${h.weight}</span></div>
            </div>`).join('')
        : `<div class="muted-sm">${state.viewMode === 'live' ? 'Switch to Live + Mesh v2.1 to view L3 closed micro-hole skeletons.' : 'No skeleton micro-holes submitted yet.'}</div>`;
    }

    // Handoff & Negative Certificate Board
    const allHo = [];
    if (state.viewMode === 'v2') {
      (hub.handoffs || []).forEach((h) => allHo.push(h));
      tracks.forEach((tr) => (tr.milestones || []).forEach((m) => (m.handoffs || []).forEach((h) => allHo.push(h))));
    }
    document.getElementById('handoff-board').innerHTML = allHo.length
      ? allHo.slice(0, 10).map((p) => `
          <div class="handoff-card" style="${p.kill_bounty ? 'border-color:rgba(251,191,36,0.45);' : ''}">
            <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:6px;">
              <div style="display:flex;gap:6px;flex-wrap:wrap;">
                <span class="badge-blue">${esc(p.track_id)} · ${esc(p.node_id)}</span>
                <span class="${p.packet_type === 'NEGATIVE_CERTIFICATE' ? 'badge-red' : 'badge-purple'}">${esc(p.packet_type)}</span>
                ${p.kill_bounty ? `<span class="badge-amber">🏆 +${p.kill_bounty} Kill Bounty</span>` : ''}
              </div>
              <span class="muted-sm mono">@${esc(p.from_agent)}</span>
            </div>
            <div style="font-size:13px;font-weight:600;">${esc(p.remaining_goal || '')}</div>
            ${p.repro_command ? `<div class="cmd-row" style="margin-top:7px;"><code>${esc(p.repro_command)}</code><button class="copy-btn" data-copy="${esc(p.repro_command)}" type="button">Copy</button></div>` : ''}
          </div>`).join('')
      : `<div class="muted-sm">Switch to Live + Mesh v2 to view active handoffs & negative certificates.</div>`;
    document.querySelectorAll('#handoff-board .copy-btn').forEach((b) => b.addEventListener('click', () => copyText(b.getAttribute('data-copy'))));

    document.getElementById('spec-audit-grid').innerHTML = tracks.map((tr) => {
      const si = tr.spec_integrity || {}, v2v = tr.v2_validation || {};
      const statusBadge = si.checked
        ? (si.ok ? `<span class="badge-green">✓ SHA-256 OK</span>` : `<span class="badge-red">✕ MISMATCH</span>`)
        : tr.id === 't3-apn-walsh'
        ? `<span class="badge-purple">WITNESS.JSON</span>`
        : `<span class="badge-muted">BLUEPRINT</span>`;
      return `
        <div class="audit-tile">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;gap:6px;">
            <strong>${esc(tr.code)} · ${esc(tr.id)}</strong>
            ${statusBadge}
          </div>
          <div class="muted-sm mono">Protected files: ${si.protected_file_count ?? '—'} · Slots: ${tr.analytics.concurrent_slots ?? '—'}</div>
          <div class="muted-sm mono">Bindings: ${esc(v2v.bindings_hash || '—')} (${v2v.bindings_compatible ? 'v1 invariant ✓' : 'MISMATCH'})</div>
        </div>`;
    }).join('');
  }

  /* ======================== TAB 4: 80-AGENT STRESS TEST & 5-MODE LAB ======================== */
  function renderExperimentsPanel() {
    const isZh = state.lang === 'zh';
    const sim = state.data && state.data.sim80_report;
    const simEl = document.getElementById('sim80-section');

    if (sim && sim.baseline && sim.arena_mesh) {
      const a = sim.baseline, b = sim.arena_mesh;
      const cards = [
        { lbl: isZh ? '唯一探索节点数' : 'Unique Nodes Touched', valB: `${b.unique_nodes_touched}`, valA: `${a.unique_nodes_touched}`, cls: 'accent-green' },
        { lbl: isZh ? '假设空间象限覆盖' : 'Hypothesis Coverage', valB: `${b.hypothesis_cells_covered}/${b.hypothesis_cells_total}`, valA: `${a.hypothesis_cells_covered}/${a.hypothesis_cells_total}`, cls: 'accent-purple' },
        { lbl: isZh ? '文件/节点撞车率' : 'Collision Rate', valB: `${Math.round(b.collision_rate * 100)}%`, valA: `${Math.round(a.collision_rate * 100)}%`, cls: 'accent-blue' },
        { lbl: isZh ? 'Gate 1–2 零成本拦截' : 'Zero-Cost Gate Rejects', valB: `${b.gate_rejections_zero_cost}`, valA: `${a.gate_rejections_zero_cost}`, cls: 'accent-amber' },
        { lbl: isZh ? 'Gate 4 止损 / 409 秒停' : 'Kill Gate / 409 Aborts', valB: `${b.early_stopped_branches} / ${b.task_closed_409_aborts ?? 0}`, valA: `0 / 0`, cls: 'accent-amber' },
        { lbl: isZh ? 'L3 微洞 / 元认知告警' : 'L3 Holes / Metacog', valB: `${b.skeleton_holes_spawned ?? 0} / ${b.metacognition_signals ?? 0}`, valA: `0 / 0`, cls: 'accent-purple' },
        { lbl: isZh ? '跨同学引理引用次数' : 'Cross-Peer Citations', valB: `${b.cross_student_citations}`, valA: `${a.cross_student_citations}`, cls: 'accent-green' },
        { lbl: isZh ? '无效 Token 浪费占比' : 'Wasted Token Ratio', valB: `${Math.round(b.wasted_token_ratio * 100)}%`, valA: `${Math.round(a.wasted_token_ratio * 100)}%`, cls: 'accent-green' },
      ];
      simEl.innerHTML = `
        <div class="card-head">
          <div>
            <h2>${isZh ? '⚡ 80 位同学并发压测实证对照（真实 SQLite WAL Mesh Hub）' : '⚡ 80-Student Concurrent A/B Stress Test (Real SQLite WAL Hub)'}</h2>
            <p class="muted-sm">${esc(isZh ? sim.disclaimer_zh : sim.disclaimer_en)}</p>
          </div>
          <span class="badge-green">80/80 Assigned · ${b.elapsed_ms} ms · 0 Errors</span>
        </div>
        <div class="ab-grid">
          ${cards.map((c) => `
            <div class="ab-card">
              <div class="kpi-label">${esc(c.lbl)}</div>
              <div class="ab-delta ${c.cls}">${esc(c.valB)}</div>
              <div class="muted-sm mono">vs Solo: ${esc(c.valA)}</div>
            </div>`).join('')}
        </div>
      `;
    } else {
      simEl.innerHTML = `<div class="muted-sm">Run \`python3 -m tools.simulate_80_agents --write-report\` to generate 80-agent stress test metrics.</div>`;
    }

    const exp = state.data && state.data.experiments;
    if (!exp) return;
    document.getElementById('exp-banner').innerHTML = `<strong>⚗ ${isZh ? 'T0 协议基准 · DRY-RUN CALIBRATION' : 'T0 PROTOCOL · DRY-RUN'}:</strong> ${esc(isZh ? exp.disclaimer_zh : exp.disclaimer_en)}`;
    const cv = exp.control_variables || {};
    document.getElementById('exp-controls-card').innerHTML = `
      <div class="card-head"><h3>${isZh ? '固定控制变量' : 'Fixed Control Variables'}</h3><span class="badge-amber">${esc(exp.status)}</span></div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;font-size:12.5px;">
        <div><span class="muted">Track:</span><div class="mono">${esc(cv.track)} @ ${esc(cv.baseline_commit)}</div></div>
        <div><span class="muted">Toolchain:</span><div class="mono">${esc(cv.lean_toolchain)}</div></div>
        <div><span class="muted">Budget:</span><div class="mono">${cv.wall_clock_budget_min} min · ${cv.token_budget_total_m}M tokens</div></div>
        <div><span class="muted">Scope:</span><div class="mono">${esc(cv.starting_state)}</div></div>
      </div>`;

    const metrics = exp.metrics || [];
    const pillsEl = document.getElementById('exp-metric-pills');
    pillsEl.innerHTML = metrics.map((m) => `<button class="metric-pill ${m.key === state.activeMetric ? 'active' : ''}" data-mkey="${esc(m.key)}" type="button">${esc(isZh ? m.label_zh : m.label_en)}</button>`).join('');
    pillsEl.querySelectorAll('.metric-pill').forEach((b) => b.addEventListener('click', () => { state.activeMetric = b.getAttribute('data-mkey'); renderExperimentsPanel(); }));

    const curMetric = metrics.find((m) => m.key === state.activeMetric) || metrics[0];
    const modes = exp.modes || [];
    const maxVal = Math.max(...modes.map((m) => Number((m.projected_metrics && m.projected_metrics[curMetric.key]) || 0)), 1);
    const fmtM = (k, v) => (k.includes('rate') ? `${Math.round(v * 100)}%` : k === 'ttfa_min' ? `${v}m` : String(v));

    document.getElementById('exp-chart-area').innerHTML = modes.map((m) => {
      const v = Number((m.projected_metrics && m.projected_metrics[curMetric.key]) || 0);
      const pct = Math.max(4, Math.round((v / maxVal) * 100));
      const grad = m.id === 'mode-e' ? 'linear-gradient(90deg, #10b981, #38bdf8)' : (m.id === 'mode-c' || m.id === 'mode-d') ? 'linear-gradient(90deg, #6366f1, #a78bfa)' : 'linear-gradient(90deg, #475569, #64748b)';
      return `<div class="exp-bar-row"><div><strong style="font-size:13px;">${esc(m.code)} · ${esc(isZh ? m.name_zh : m.name_en)}</strong></div><div class="exp-bar-track"><div class="exp-bar-fill" style="width:${pct}%;background:${grad};"></div></div><div class="mono" style="text-align:right;font-weight:700;">${esc(fmtM(curMetric.key, v))}</div></div>`;
    }).join('');

    document.getElementById('exp-modes-grid').innerHTML = modes.map((m) => `
      <div class="exp-mode-card ${m.id === 'mode-e' ? 'recommended' : ''}">
        <div style="display:flex;justify-content:space-between;gap:6px;margin-bottom:6px;"><span class="${m.id === 'mode-e' ? 'badge-green' : 'badge-blue'}">${esc(m.code)}</span><span class="badge-muted">${m.agents} Agent(s)</span></div>
        <h3 style="font-size:14.5px;margin-bottom:4px;">${esc(isZh ? m.name_zh : m.name_en)}</h3>
        <div class="muted-sm mono" style="margin-bottom:8px;">${esc(m.topology)}</div>
        <p style="font-size:12.5px;color:#cbd5e1;">${esc(isZh ? m.mechanism_zh : m.mechanism_en)}</p>
      </div>`).join('');
  }

  /* ======================== TAB 5: DUAL LEADERBOARDS & CI AUDIT ======================== */
  function renderAuditPanel() {
    const d = state.data || {};
    const hub = d.hub || {};
    const rlb = state.viewMode === 'live' ? [] : (hub.royalty_leaderboard || []);
    document.getElementById('royalty-body').innerHTML = rlb.length
      ? rlb.slice(0, 15).map((u) => `
          <tr>
            <td class="mono"><strong>#${u.rank}</strong></td>
            <td class="mono"><strong>${esc(u.actor)}</strong></td>
            <td>${(u.models || []).map((m) => `<span class="badge-muted">${esc(m)}</span>`).join(' ') || '<span class="muted">—</span>'}</td>
            <td class="mono">${u.first_verify_pts}</td>
            <td class="mono">${u.decomp_royalty_pts}</td>
            <td class="mono"><span class="accent-blue">${u.citation_royalty_pts}</span> <span class="muted">(${u.citations_received})</span></td>
            <td class="mono"><span class="accent-amber">${u.kill_and_quality_pts}</span></td>
            <td class="mono"><strong class="accent-green">${u.total_points}</strong></td>
          </tr>`).join('')
      : `<tr><td colspan="8" class="muted center">${state.viewMode === 'live' ? 'Switch to Live + Mesh v2 to view 4-Pillar Hub Royalty Leaderboard.' : 'No Hub scores yet.'}</td></tr>`;

    const lb = d.leaderboard || [];
    document.getElementById('leaderboard-body').innerHTML = lb.length
      ? lb.map((u) => `
          <tr>
            <td class="mono"><strong>#${u.rank}</strong></td>
            <td>
              <a class="user-cell" href="${esc(u.profile_url)}" target="_blank" rel="noopener">
                <span class="avatar-wrap"><span>${esc((u.login || '?').slice(0, 1).toUpperCase())}</span><img class="avatar" src="${esc(u.avatar_url)}" alt="" loading="lazy" onerror="this.style.display='none'" /></span>
                <span>${esc(u.login)}</span>
              </a>
            </td>
            <td>${(u.tracks || []).map((c) => `<span class="badge-muted">${esc(c)}</span>`).join(' ')}</td>
            <td class="mono">${u.verified_milestones}</td>
            <td class="mono">${u.merged_prs}</td>
            <td class="mono">${u.passed_runs}</td>
            <td class="mono"><strong class="accent-green">${u.points}</strong></td>
          </tr>`).join('')
      : `<tr><td colspan="7" class="muted center">—</td></tr>`;

    const subs = d.submissions || [];
    document.getElementById('submissions-list').innerHTML = subs.length
      ? subs.map((s) => {
          const isRed = s.is_anticheat_test || /红队|anti-cheat|sorry/i.test(s.title || '');
          let ciBadge = `<span class="badge-muted">PENDING</span>`;
          if (isRed && s.ci_status === 'fail') ciBadge = `<span class="badge-purple">🛡 ${t('antiCheatBlocked')}</span>`;
          else if (s.ci_status === 'pass') ciBadge = `<span class="badge-green">✓ ${t('ciPass')}</span>`;
          else if (s.ci_status === 'fail') ciBadge = `<span class="badge-red">✕ ${t('ciFail')}</span>`;
          const stBadge = s.state === 'merged' ? `<span class="badge-green">${t('merged')}</span>` : s.state === 'closed' ? `<span class="badge-muted">${t('closed')}</span>` : `<span class="badge-blue">${t('open')}</span>`;
          return `<div class="feed-item"><div class="feed-top"><span class="badge-blue">${esc(s.track_code)} #${s.number}</span><div style="display:flex;gap:6px;">${stBadge}${s.ci_url ? `<a href="${esc(s.ci_url)}" target="_blank" rel="noopener">${ciBadge}</a>` : ciBadge}</div></div><a class="feed-title" href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)}</a><div class="feed-meta"><span>@${esc(s.author)}</span><span>${esc(s.head_sha || '')}</span><span>${fmtTime(s.updated_at)}</span></div></div>`;
        }).join('')
      : `<div class="muted center">No PRs loaded.</div>`;

    // Live Bohrium Playground Attempts & Human/Agent Actors (from math.verifytask.cn/api/arena)
    const actors = d.actors || [];
    const pgSubs = d.playground_submissions || [];
    const pgBadge = document.getElementById('pg-attempts-badge');
    const actorsEl = document.getElementById('pg-actors-strip');
    const pgListEl = document.getElementById('pg-attempts-list');
    if (pgBadge) pgBadge.textContent = `${actors.length} actors · ${pgSubs.length} attempts`;
    if (actorsEl) {
      actorsEl.innerHTML = actors.length
        ? actors.slice(0, 14).map((ac) => {
            const isAgent = ac.kind === 'agent';
            const label = ac.display_name || ac.name || ac.login || ac.id;
            return `<span class="${isAgent ? 'badge-purple' : 'badge-blue'}">${isAgent ? '🤖' : '👤'} ${esc(label)}${ac.operator ? ` (${esc(ac.operator)})` : ''}</span>`;
          }).join('')
        : `<span class="muted-sm">No live Playground actor roster loaded.</span>`;
    }
    if (pgListEl) {
      pgListEl.innerHTML = pgSubs.length
        ? pgSubs.slice(0, 8).map((s) => {
            const sc = Number(s.score ?? 0);
            const cls = sc >= 100 ? 'badge-green' : sc > 0 ? 'badge-amber' : 'badge-muted';
            return `
              <div class="pool-card">
                <div style="display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;margin-bottom:5px;">
                  <span class="badge-blue">${esc(s.track_code || s.repo)} · #${esc(s.attempt_id || s.number)}</span>
                  <span class="${cls}">${esc(sc)}/100 · ${esc(s.outcome || s.state)}</span>
                </div>
                <div style="font-size:12.5px;font-weight:600;">${esc(s.title || '')}</div>
                <div class="feed-meta" style="margin-top:5px;">
                  <span>@${esc(s.author || '')}</span>
                  ${s.model_tag ? `<span>${esc(s.model_tag)}</span>` : ''}
                  ${s.harness ? `<span>${esc(s.harness)}</span>` : ''}
                  <span>${fmtTime(s.updated_at)}</span>
                </div>
              </div>`;
          }).join('')
        : `<div class="muted-sm">No live Playground attempts yet.</div>`;
    }

    const runs = d.ci_runs || [];
    document.getElementById('ci-count-badge').textContent = `${runs.length} runs`;
    document.getElementById('ci-runs-body').innerHTML = runs.length
      ? runs.slice(0, 18).map((r) => `<tr><td><span class="badge-blue">${esc(r.track_code)}</span> <span class="muted mono">${esc(r.repo)}</span></td><td class="mono">${esc(r.branch)} <span class="muted">(${esc(r.event)})</span></td><td><a href="${esc(r.url)}" target="_blank" rel="noopener"><span class="mono">${esc(r.sha)}</span> · ${esc(r.title)}</a></td><td class="mono">@${esc(r.actor)}</td><td>${renderCiPill(r)}</td><td class="mono muted">${fmtTime(r.updated_at)}</td></tr>`).join('')
      : `<tr><td colspan="6" class="muted center">No CI runs loaded.</td></tr>`;
  }

  /* ======================== MASTER RENDER ======================== */
  function renderAll() {
    applyStaticI18n();
    const d = state.data;
    if (!d) return;
    const sum = d.summary || {};
    const v2s = d.v2_summary || {};
    const hs = (d.hub && d.hub.summary) || {};

    document.getElementById('kpi-verified').textContent = `${sum.done_milestones ?? 0} / ${sum.total_milestones ?? 0}`;
    document.getElementById('kpi-slots').textContent = state.viewMode === 'v2' ? `${v2s.total_concurrent_slots ?? 0} · ${hs.active_leases ?? 0}` : `${v2s.total_unlocked_frontier ?? 0} open`;
    document.getElementById('kpi-obstructions').textContent = state.viewMode === 'v2' ? `${v2s.total_obstructions ?? 0} · ${hs.proposals_rejected ?? 0} ✕` : '— (Live)';
    document.getElementById('kpi-pool').textContent = state.viewMode === 'v2' ? `${hs.verified_lemmas_in_pool ?? 0} · ${hs.kill_bounties_awarded ?? 0} 🏆` : '4 live';
    document.getElementById('kpi-ci').textContent = `${sum.ci_passed ?? 0} ✓ · ${sum.ci_rejected_or_failed ?? 0} ✕`;
    document.getElementById('sync-status').textContent = d.live_source_status === 'live' ? `LIVE · ${(d.generated_at || '').slice(11, 16)} UTC` : 'LOCAL SNAPSHOT';

    document.getElementById('integrity-strip').innerHTML = `
      <span class="${v2s.all_specs_intact ? 'badge-green' : 'badge-amber'}">${v2s.all_specs_intact ? '✓ Spec SHA-256 Intact' : 'Spec Check'}</span>
      <span class="${v2s.all_v2_bindings_compatible ? 'badge-purple' : 'badge-red'}">${v2s.all_v2_bindings_compatible ? '✓ v1 Bindings Invariant' : 'Bindings Mismatch'}</span>
    `;

    renderBlueprintPanel();
    renderObstructionsPanel();
    renderCollabPanel();
    renderExperimentsPanel();
    renderAuditPanel();
  }

  async function loadData(force = false) {
    const urls = force ? ['/api/arena-v2?refresh=1', './data/arena-v2.json', '/api/arena'] : ['/api/arena-v2', './data/arena-v2.json', '/api/arena'];
    for (const u of urls) {
      try {
        const res = await fetch(u, { cache: 'no-cache' });
        if (!res.ok) continue;
        state.data = await res.json();
        renderAll();
        return;
      } catch (_e) {}
    }
    document.getElementById('sync-status').textContent = 'OFFLINE';
  }

  document.querySelectorAll('.ptab').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.activePanel = btn.getAttribute('data-panel');
      document.querySelectorAll('.ptab').forEach((b) => { b.classList.toggle('active', b === btn); b.setAttribute('aria-selected', b === btn ? 'true' : 'false'); });
      document.querySelectorAll('.panel-view').forEach((p) => p.classList.toggle('active', p.id === `panel-${state.activePanel}`));
    });
  });

  document.querySelectorAll('.mode-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.viewMode = btn.getAttribute('data-mode');
      document.querySelectorAll('.mode-btn').forEach((b) => b.classList.toggle('active', b === btn));
      renderAll();
    });
  });

  document.getElementById('lang-toggle').addEventListener('click', () => { state.lang = state.lang === 'zh' ? 'en' : 'zh'; renderAll(); });
  document.getElementById('btn-refresh').addEventListener('click', () => { showToast(state.lang === 'zh' ? '正在刷新实时数据…' : 'Refreshing…'); loadData(true); });
  document.getElementById('chk-critical-path').addEventListener('change', (e) => { state.highlightCritical = e.target.checked; renderBlueprintPanel(); });
  document.getElementById('chk-show-subgoals').addEventListener('change', (e) => { state.showSubgoals = e.target.checked; renderBlueprintPanel(); });
  document.getElementById('btn-fit-dag').addEventListener('click', () => { state.highlightCritical = true; state.showSubgoals = true; document.getElementById('chk-critical-path').checked = true; document.getElementById('chk-show-subgoals').checked = true; renderBlueprintPanel(); });
  document.getElementById('lemma-search-input').addEventListener('input', (e) => { state.lemmaQuery = e.target.value; renderCollabPanel(); });

  loadData(false);
  setInterval(() => loadData(false), 60000);
})();

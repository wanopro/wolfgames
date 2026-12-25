// 주사위 게임 6종: 주사위 굴리기 / 숫자 뒤집기 잭팟 / 5개 주사위 / 789 / 주사위 대결 / 숫자 맞추기
import { C, S, h, btn, top, stepper, toggle, setupPanel, resultOverlay, liveCanvas, vibe, drawDie, dieSvg, sleep, rnd, animate } from './core.js';
import { splitStage, hub, choice } from './games-quick.js';
import { region, lines, text, badge } from './split.js';

// ===================== 1-1 주사위 굴리기 =====================
export function rollDice(root, back) {
  const s = S();
  const HOLD = 500, TAP = 300, DTAP = 400;
  const active = new Map();
  const placed = [];
  let lastTap = 0, lastPos = { x: 0, y: 0 };
  const reset = () => { placed.length = 0; };

  const body = h('div', { class: 'body' });
  const hint = h('div', { class: 'h-sub', style: 'position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:18px;line-height:28px;padding:24px;white-space:pre-line;pointer-events:none' }, s.rollHint);
  root.append(top(s.rollTitle, back, btn(s.reset, reset, 'tbtn accent')), body);
  body.append(hint);

  const pick = () => {
    const used = [...active.values()].map((a) => a.color).concat(placed.map((p) => p.color));
    return C.players.find((c) => !used.includes(c)) || C.players[rnd(0, C.players.length - 1)];
  };
  const pos = (e) => { const r = cv.canvas.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };

  const cv = liveCanvas(body, (ctx) => {
    const now = performance.now();
    hint.style.display = active.size || placed.length ? 'none' : 'flex';
    // 2개 이상 나오면 제일 높은 수·제일 낮은 수 강조 (전부 같으면 강조 안 함)
    const vals = placed.map((d) => d.value), hi = Math.max(...vals), lo = Math.min(...vals), mark = placed.length >= 2 && hi !== lo;
    const tt = now / 1000, pulse = 1 + Math.sin(tt * 5) * 0.04;
    for (const d of placed) {
      const isHi = mark && d.value === hi, isLo = mark && d.value === lo;
      ctx.save();
      if (isHi) {
        const g = ctx.createRadialGradient(d.x, d.y, 20, d.x, d.y, 82); g.addColorStop(0, 'rgba(255,200,40,.75)'); g.addColorStop(1, 'rgba(255,200,40,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(d.x, d.y, 82, 0, 7); ctx.fill();
        for (let k = 0; k < 8; k++) { const a = tt * 1.2 + k * Math.PI / 4, r2 = 70 + Math.sin(tt * 6 + k) * 6; ctx.strokeStyle = 'rgba(255,215,64,.9)'; ctx.lineWidth = 4; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(d.x + Math.cos(a) * 58, d.y + Math.sin(a) * 58); ctx.lineTo(d.x + Math.cos(a) * r2, d.y + Math.sin(a) * r2); ctx.stroke(); }
      } else if (isLo) {
        const g = ctx.createRadialGradient(d.x, d.y, 20, d.x, d.y, 80); g.addColorStop(0, 'rgba(255,61,90,.7)'); g.addColorStop(1, 'rgba(255,61,90,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(d.x, d.y, 80, 0, 7); ctx.fill();
      }
      ctx.globalAlpha = mark && !isHi && !isLo ? 0.4 : 1;
      ctx.beginPath(); ctx.arc(d.x, d.y, 47.5, 0, 7); ctx.fillStyle = d.color + '38'; ctx.fill();
      ctx.translate(d.x, d.y); const sc = isHi || isLo ? 1.25 * pulse : mark ? 0.9 : 1; ctx.scale(sc, sc);
      if (isLo) ctx.rotate(Math.sin(tt * 9) * 0.08);
      drawDie(ctx, 0, 0, 64, d.value, isHi ? '#FFC107' : isLo ? '#FF3D5A' : d.color);
      ctx.restore();
      if (isHi || isLo) {
        const lab = isHi ? s.hiTag : s.loTag, col = isHi ? '#FFC107' : '#FF3D5A';
        ctx.font = '900 16px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        const w = ctx.measureText(lab).width + 22;
        ctx.fillStyle = col; ctx.beginPath(); ctx.roundRect(d.x - w / 2, d.y + 50, w, 28, 14); ctx.fill();
        ctx.fillStyle = isHi ? '#000' : '#fff'; ctx.fillText(lab, d.x, d.y + 65);
      }
    }
    for (const a of active.values()) {
      const p = Math.min(1, (now - a.start) / HOLD);
      if (!a.ready && p >= 1) { a.ready = true; vibe.strong(); }
      ctx.beginPath(); ctx.arc(a.x, a.y, 50, 0, 7); ctx.fillStyle = a.color; ctx.fill();
      ctx.beginPath(); ctx.arc(a.x, a.y, 59.6, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * p);
      ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.strokeStyle = a.ready ? '#fff' : a.color; ctx.stroke();
      if (a.ready) { ctx.beginPath(); ctx.arc(a.x, a.y, 27.5, 0, 7); ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fill(); }
    }
  });
  const el = cv.canvas;
  el.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    try { el.setPointerCapture(e.pointerId); } catch (_) { /* 무시 */ }
    const p = pos(e);
    active.set(e.pointerId, { ...p, start: performance.now(), color: pick(), value: rnd(1, 6), ready: false });
    vibe.tap();
  });
  el.addEventListener('pointermove', (e) => { const a = active.get(e.pointerId); if (a) Object.assign(a, pos(e)); });
  const up = (e) => {
    const a = active.get(e.pointerId);
    if (!a) return;
    active.delete(e.pointerId);
    const now = performance.now(), held = now - a.start;
    if (held >= HOLD) placed.push({ x: a.x, y: a.y, value: a.value, color: a.color });
    else if (held < TAP) {
      if (now - lastTap < DTAP && Math.hypot(a.x - lastPos.x, a.y - lastPos.y) < 60) { reset(); vibe.strong(); lastTap = 0; }
      else { lastTap = now; lastPos = { x: a.x, y: a.y }; }
    }
  };
  el.addEventListener('pointerup', up);
  el.addEventListener('pointercancel', (e) => active.delete(e.pointerId));
  return () => cv.stop();
}

// ===================== 1-2 숫자 뒤집기 잭팟 =====================
export function shutBox(root, back) {
  const s = S();
  let players = 2;
  root.append(top(s.shutTitle, back));
  const body = h('div', { class: 'body' });
  root.append(body);
  let alive = true;

  const setup = () => {
    body.replaceChildren(setupPanel(s.shutDesc, play, stepper(s.players, players, 1, 8, (v) => { players = v; })));
  };

  const play = () => {
    const flipped = Array(12).fill(false);
    let turn = 0, dice = [1, 1], phase = 'roll', second = 0;
    const wrap = h('div', { class: 'body pad center', style: 'gap:12px' });
    body.replaceChildren(wrap);

    const options = () => new Set([dice[0], dice[1], dice[0] + dice[1]].filter((n) => n <= 12 && !flipped[n - 1]));
    const nextTurn = () => { turn = (turn + 1) % players; phase = 'roll'; render(); };
    const reset = () => { flipped.fill(false); turn = 0; dice = [1, 1]; phase = 'roll'; render(); };

    const flip = (n) => {
      flipped[n - 1] = true;
      vibe.tap();
      if (flipped.every(Boolean)) { phase = 'win'; vibe.strong(); render(); return; }
      if (phase === 'second') { nextTurn(); return; }
      const [a, b] = dice;
      const isDie = n !== a + b && (n === a || n === b);
      const other = n === a ? b : a;
      if (isDie && a !== b && !flipped[other - 1]) { second = other; phase = 'second'; render(); } else nextTurn();
    };

    const roll = async () => {
      phase = 'rolling'; render();
      for (let i = 0; i < 10 && alive; i++) { dice = [rnd(1, 6), rnd(1, 6)]; render(); await sleep(60); }
      if (!alive) return;
      dice = [rnd(1, 6), rnd(1, 6)];
      phase = options().size ? 'pick' : 'nomove';
      render();
    };

    const render = () => {
      const avail = phase === 'pick' ? options() : phase === 'second' ? new Set([second]) : new Set();
      const color = C.players[turn % C.players.length];
      const tiles = h('div', { class: 'tiles' });
      for (let n = 1; n <= 12; n++) {
        const t = h('button', { class: 'tile' + (flipped[n - 1] ? ' off' : avail.has(n) ? ' on' : '') }, n);
        if (avail.has(n)) t.onclick = () => flip(n);
        tiles.append(t);
      }
      const msg = { roll: s.rollPrompt, rolling: s.rolling, pick: s.pickPrompt([...avail].sort((x, y) => x - y).join(', ')), second: s.pickSecond(second), nomove: s.noMove, win: '' }[phase];
      let action = h('div', { style: 'height:56px;flex:none' });
      if (phase === 'roll') action = btn(s.throwDice, roll);
      else if (phase === 'nomove') action = btn(s.nextPlayer, nextTurn);
      else if (phase === 'second') action = btn(s.endTurn, nextTurn, 'btn alt');
      wrap.replaceChildren(
        h('div', { style: `color:${color};font-size:28px;font-weight:700` }, players === 1 ? s.solo : s.turnOf(turn + 1)),
        h('div', { class: 'h-sub', style: 'font-size:14px;margin-top:-6px' }, s.numbersLeft(flipped.filter((f) => !f).length)),
        tiles,
        h('div', { class: 'grow' }),
        h('div', { class: 'dicebar' }, dieSvg(dice[0], 76), dieSvg(dice[1], 76), `= ${dice[0] + dice[1]}`),
        h('div', { class: 'msg' + (phase === 'nomove' ? ' win' : '') }, msg),
        action);
      if (phase === 'win') resultOverlay(wrap, players === 1 ? s.jackpot : s.playerWins(turn + 1), s.flippedLast, s.playAgain, reset, s.changePlayers, setup);
    };
    render();
  };

  setup();
  return () => { alive = false; };
}

// ===================== 1-3 5개 주사위 =====================
export function fiveDice(root, back) {
  const s = S();
  let n = 2, alive = true;

  const setup = () => {
    root.replaceChildren(top(s.fiveTitle, back), h('div', { class: 'body' }, setupPanel(s.fiveDesc, play, stepper(s.players, n, 2, 4, (v) => { n = v; }))));
  };

  const play = () => {
    const counts = Array(n).fill(5);
    let faces = Array.from({ length: n }, () => []);
    let slots = Array(n).fill('wait');
    let phase = 'playing', losers = [];
    const safe = Array(n).fill(false); // 주사위를 다 없애 탈출한 사람
    const fd = h('div', { class: 'fd' });
    root.replaceChildren(fd);
    const active = () => [...Array(n).keys()].filter((i) => !safe[i]);
    /** 시계방향으로 다음, 아직 탈출하지 않은 사람 */
    const nextActive = (i, act) => { for (let k = 1; k <= n; k++) { const j = (i + k) % n; if (act.includes(j)) return j; } return i; };

    const applyResults = async () => {
      if (phase !== 'playing') return;
      phase = 'applying'; render();
      await sleep(1800);
      if (!alive) return;
      const act = active();
      const ones = faces.map((f) => f.filter((v) => v === 1).length);
      const sixes = faces.map((f) => f.filter((v) => v === 6).length);
      const add = Array(n).fill(0);
      for (const i of act) add[nextActive(i, act)] += sixes[i];
      for (const i of act) counts[i] = counts[i] - ones[i] - sixes[i] + add[i];
      const justSafe = act.filter((i) => counts[i] === 0);
      justSafe.forEach((i) => { safe[i] = true; });
      faces = faces.map(() => []); slots = slots.map((_, i) => (safe[i] ? 'safe' : 'wait'));
      const left = active();
      if (left.length <= 1) {
        losers = left.length === 1 ? left : justSafe; // 마지막이 동시에 0개면 그 사람들이 공동 패배
        phase = 'over'; vibe.strong();
      } else { phase = 'playing'; if (justSafe.length) vibe.tap(); }
      render();
    };

    const roll = async (i) => {
      if (phase !== 'playing' || slots[i] !== 'wait') return;
      slots[i] = 'rolling'; vibe.tap();
      for (let k = 0; k < 12 && alive; k++) { faces[i] = Array.from({ length: counts[i] }, () => rnd(1, 6)); render(); await sleep(60); }
      if (!alive) return;
      faces[i] = Array.from({ length: counts[i] }, () => rnd(1, 6));
      slots[i] = 'done'; vibe.tap(); render();
      if (active().every((x) => slots[x] === 'done')) applyResults();
    };

    const restart = () => { counts.fill(5); safe.fill(false); faces = faces.map(() => []); slots = slots.map(() => 'wait'); losers = []; phase = 'playing'; render(); };

    const area = (i, rotated) => {
      const color = C.players[i], slot = slots[i], lose = losers.includes(i), isSafe = safe[i] && !lose;
      const canTap = phase === 'playing' && slot === 'wait';
      const bg = lose ? '66' : isSafe ? '0A' : canTap ? '38' : '14';
      const vals = slot === 'safe' ? [] : slot !== 'wait' ? faces[i] : Array(counts[i]).fill(0);
      const ds = vals.length <= 6 ? 44 : vals.length <= 10 ? 34 : 26;
      const marked = slot === 'done';
      const dice = h('div', { class: 'dice' }, vals.map((v) => dieSvg(v, ds, marked && v === 6 ? C.accent : marked && v === 1 ? C.win : null, marked && v === 1 ? 0.25 : 1)));
      let st = '';
      if (lose) st = s.fiveLoserSub;
      else if (isSafe) st = '';
      else if (phase !== 'over') {
        if (slot === 'wait') st = s.tapToRoll;
        else if (slot === 'rolling') st = s.rolling;
        else {
          const act = active();
          const ones = faces[i].filter((v) => v === 1).length, sixes = faces[i].filter((v) => v === 6).length;
          st = s.outPass(ones, nextActive(i, act) + 1, sixes) + (phase === 'playing' ? '\n' + s.waitingOthers : '');
        }
      }
      const status = lose ? h('div', { class: 'pc win', style: 'font-size:24px;font-weight:900' }, '💀')
        : isSafe ? h('div', { class: 'pc', style: 'font-size:22px;font-weight:900;color:var(--text)' }, s.fiveSafe)
          : h('div', { class: 'pc' }, s.diceLeft(counts[i]));
      const a = h('div', { class: 'area' + (rotated ? ' rot' : ''), style: `background:${color}${bg};border-color:${color}${canTap ? 'ff' : isSafe ? '40' : '80'};border-width:${canTap ? 3 : 2}px;${isSafe ? 'opacity:.55' : ''}` },
        h('div', { class: 'pn', style: `color:${color}` }, s.playerN(i + 1)),
        status,
        dice,
        h('div', { class: 'st' + (slot === 'wait' ? ' big' : '') + (lose ? ' win' : ''), style: slot === 'wait' ? `color:${color}` : '' }, st));
      if (canTap) a.addEventListener('click', () => roll(i));
      return a;
    };

    const bar = () => {
      const text = phase === 'playing' ? s.tapYourArea(active().filter((x) => slots[x] !== 'done').length)
        : phase === 'applying' ? s.allRolled : s.fiveLoser(losers.map((i) => 'P' + (i + 1)).join(', '));
      return h('div', { class: 'bar' },
        btn(s.exit, setup, 'tbtn'),
        h('div', { class: 'mid' + (phase === 'over' ? ' win' : '') }, text),
        phase === 'over' ? btn(s.again, restart, 'tbtn accent') : h('div', { style: 'width:64px' }));
    };

    const render = () => {
      if (n === 2) fd.replaceChildren(h('div', { class: 'half' }, area(1, true)), bar(), h('div', { class: 'half' }, area(0, false)));
      else if (n === 3) fd.replaceChildren(h('div', { class: 'half' }, area(1, true), area(2, true)), bar(), h('div', { class: 'half' }, area(0, false)));
      else fd.replaceChildren(h('div', { class: 'half' }, area(1, true), area(2, true)), bar(), h('div', { class: 'half' }, area(0, false), area(3, false)));
    };
    render();
  };

  setup();
  return () => { alive = false; };
}

// ===================== 1-4 789 =====================
/** 합의 뒷자리 → 결과 종류 */
export function judge789(sum, rev) {
  const d = sum % 10;
  if (d === 7) return 'top';
  if (d === 8) return 'half';
  if (d === 9) return 'shot';
  if (d === 6 && rev) return 'rev';
  return 'pass';
}

export function d789(root, back) {
  const s = S();
  let n = 4, rev = true;
  let alive = true;
  const setup = () => {
    root.replaceChildren(top(s.d789Title, back), h('div', { class: 'body' }, setupPanel(s.d789Desc, play,
      stepper(s.players, n, 2, 8, (v) => { n = v; }),
      toggle(s.d789RevOpt, rev, (v) => { rev = v; }))));
  };

  const play = () => {
    let turn = 0, dir = 1, busy = false;
    let vals = [rnd(1, 6), rnd(1, 6)], anim = null, shown = false, lastRoller = 0;
    const RES = {
      top: { t: s.d789Top, e: '😅', c: C.accent },
      half: { t: s.d789Half, e: '😬', c: '#FF9800' },
      shot: { t: s.d789Shot, e: '🔥', c: C.win },
      rev: { t: s.d789Rev, e: '🔄', c: '#448AFF' },
      pass: { t: s.d789Pass, e: '👉', c: C.sub },
    };
    const turnEl = h('div', { class: 'turn' });
    const resEl = h('div', { class: 'bigres' });
    const stage = h('div', { style: 'flex:1;position:relative;width:100%;min-height:0;cursor:pointer' });
    const hint = h('div', { class: 'h-sub', style: 'text-align:center;padding:0 0 18px;font-size:16px;color:var(--sub)' }, s.d789Tap);
    const g = h('div', { class: 'g7' }, turnEl, stage, resEl, hint);
    root.replaceChildren(top(s.d789Title, setup), h('div', { class: 'body' }, g));

    const showTurn = (roller) => {
      const arrow = dir === 1 ? '↻' : '↺';
      turnEl.replaceChildren(h('span', { style: `color:${C.players[turn % C.players.length]}` }, s.playerN(turn + 1)), ' ', h('span', { style: 'color:var(--sub)' }, arrow),
        h('small', {}, roller != null ? s.playerN(roller + 1) + ' → ' + s.playerN(turn + 1) : ''));
    };
    showTurn(null);

    liveCanvas(stage, (ctx, w, hh) => {
      const size = Math.min(110, w * 0.3), cy = hh * 0.55;
      const now = performance.now();
      let p = 1;
      if (anim) { p = Math.min(1, (now - anim.t0) / anim.ms); if (now - anim.last > 70 && p < 0.92) { anim.last = now; vals = [rnd(1, 6), rnd(1, 6)]; } }
      [-1, 1].forEach((side, i) => {
        const x = w / 2 + side * size * 0.75;
        const bounce = anim ? Math.abs(Math.sin(p * Math.PI * (3 + i * 0.5))) * (1 - p) * hh * 0.35 : 0;
        const rot = anim ? (1 - p) * (1 - p) * Math.PI * (5 + i) * side : 0;
        ctx.save(); ctx.translate(x, cy - bounce); ctx.rotate(rot);
        drawDie(ctx, 0, 0, size, vals[i], shown ? C.players[lastRoller % C.players.length] : null);
        ctx.restore();
        ctx.beginPath(); ctx.ellipse(x, cy + size * 0.62, size * 0.42 * (1 - bounce / hh), size * 0.08, 0, 0, 7); ctx.fillStyle = 'rgba(0,0,0,.35)'; ctx.fill();
      });
    });

    const roll = async () => {
      if (busy) return;
      busy = true; shown = false; vibe.tap();
      resEl.replaceChildren(); hint.style.visibility = 'hidden';
      const roller = turn; lastRoller = roller;
      anim = { t0: performance.now(), ms: 1100, last: 0, roller };
      const final = [rnd(1, 6), rnd(1, 6)];
      await sleep(1020); if (!alive) return;
      vals = final; await sleep(90); if (!alive) return;
      anim = null; shown = true;
      const sum = final[0] + final[1], kind = judge789(sum, rev), r = RES[kind];
      if (kind === 'pass') vibe.tap(); else vibe.strong();
      if (kind === 'rev') dir = -dir;
      resEl.replaceChildren(h('div', { class: 'pops', style: `color:${r.c}` }, `${r.e} ${r.t}`), h('small', {}, s.d789Sum(sum)));
      turn = (turn + dir + n) % n;
      showTurn(roller);
      hint.style.visibility = 'visible';
      busy = false;
    };
    stage.addEventListener('click', roll);
    hint.addEventListener('click', roll);
  };

  setup();
  return () => { alive = false; };
}

// ===================== 1-5 주사위 대결 =====================
/** 합 또는 곱 */
export const duelValue = (faces, mul) => faces.reduce((a, b) => (mul ? a * b : a + b), mul ? 1 : 0);
export function diceDuel(root, back) {
  const s = S();
  let n = 2, dice = 2, mul = false, cv = null;
  const setup = () => {
    if (cv) { cv.stop(); cv = null; }
    root.replaceChildren(top(s.duelTitle, back), h('div', { class: 'body' }, setupPanel(s.duelDesc, play,
      stepper(s.players, n, 2, 4, (v) => { n = v; }), stepper(s.duelDice, dice, 2, 4, (v) => { dice = v; }),
      choice(s.duelMode, [[false, `➕ ${s.duelSum}`], [true, `✖️ ${s.duelMul}`]], mul, (v) => { mul = v; }))));
  };
  const play = () => {
    const g = {};
    const round = () => { g.faces = Array.from({ length: n }, () => Array(dice).fill(0)); g.rollAt = Array(n).fill(null); g.done = false; };
    round();
    const ROLL = 0.7;
    const game = {
      n,
      tap: (i, t) => { if (g.done || g.rollAt[i] !== null) return; g.rollAt[i] = t; g.faces[i] = Array.from({ length: dice }, () => rnd(1, 6)); vibe.tap(); },
      hub: () => { if (g.done) { round(); vibe.tap(); } },
      draw(ctx, W, H, t, secs) {
        const settled = g.rollAt.map((r) => r !== null && t - r >= ROLL);
        if (!g.done && settled.every(Boolean)) { g.done = true; vibe.strong(); }
        const vals = g.faces.map((f) => duelValue(f, mul)), hi = Math.max(...vals), lo = Math.min(...vals), mark = g.done && hi !== lo;
        secs.forEach((sec, i) => {
          const isHi = mark && vals[i] === hi, isLo = mark && vals[i] === lo, rolling = g.rollAt[i] !== null && !settled[i];
          const fill = isHi ? '#3D3416' : isLo ? '#4A1820' : g.rollAt[i] === null ? '#24304A' : '#1E1E2A';
          region(ctx, sec, fill, (c, sc) => {
            text(c, `P${i + 1}`, 0, -82 * sc, 20 * sc, C.players[i]);
            const ds = 46 * sc, gap = 8 * sc, total = dice * ds + (dice - 1) * gap;
            for (let k = 0; k < dice; k++) {
              const v = rolling ? rnd(1, 6) : g.faces[i][k];
              const jx = rolling ? Math.sin(t * 50 + k) * 3 : 0, jy = rolling ? Math.cos(t * 43 + k * 2) * 3 : 0;
              c.save(); c.translate(-total / 2 + ds / 2 + k * (ds + gap) + jx, -22 * sc + jy); if (rolling) c.rotate(Math.sin(t * 30 + k) * 0.4);
              drawDie(c, 0, 0, ds, g.rollAt[i] === null ? 0 : v, isHi ? '#FFC107' : isLo ? '#FF3D5A' : null); c.restore();
            }
            if (g.rollAt[i] === null) text(c, s.tapToRoll, 0, 30 * sc, 20 * sc, C.players[i], 900);
            else if (!rolling) text(c, mul ? s.duelMulN(vals[i]) : s.duelSumN(vals[i]), 0, 34 * sc, 30 * sc, '#fff', 900);
            if (isHi) badge(c, s.hiTag, 0, 72 * sc, sc, '#FFC107', '#000');
            if (isLo) badge(c, s.loTag, 0, 72 * sc, sc, '#FF3D5A', '#fff');
          }, isHi ? '#FFC107' : isLo ? '#FF3D5A' : null);
        });
        lines(ctx, secs, W, H);
        hub(ctx, W, H, 34, '#121826', () => text(ctx, g.done ? '🔄' : mul ? '✖️' : '➕', W / 2, H / 2 + 2, 24, '#FFD740', 900));
        if (g.done) text(ctx, s.tapHubAgain, W / 2, H / 2 + 62, 13, '#fff', 700);
      },
    };
    cv = splitStage(root, s.duelTitle, setup, game);
  };
  setup();
  return () => { if (cv) cv.stop(); };
}

// ===================== 1-6 숫자 맞추기 (v2.3) =====================
// 매판 숫자를 하나 정하고(가운데 크게), 각자 손가락을 0.5초 눌러 주사위를 굴려요 — 그 숫자가 나온 사람이 당첨.
// 두 번 톡톡 = 당첨자 있으면 새 숫자, 없으면 같은 숫자로 이어서 / 위 🔄 버튼 = 언제든 새 숫자
export function numMatch(root, back) {
  const s = S();
  const HOLD = 500, TAP = 300, DTAP = 400;
  const active = new Map(), placed = [];
  let target = 0, lastTap = 0, lastPos = { x: 0, y: 0 }, pickedAt = 0, hitBuzz = 0;
  const body = h('div', { class: 'body' });
  const picker = h('div', { class: 'nmpick' });
  const hint = h('div', { class: 'h-sub', style: 'position:absolute;left:0;right:0;bottom:22px;text-align:center;font-size:16px;line-height:24px;padding:0 24px;white-space:pre-line;pointer-events:none' });
  root.append(top(s.nmTitle, back, btn(s.nmNew, () => newRound(), 'tbtn accent')), body);

  const choose = (v) => { target = v; pickedAt = performance.now(); placed.length = 0; picker.style.display = 'none'; vibe.strong(); };
  let rb = null;
  const newRound = () => {
    placed.length = 0; active.clear(); target = 0;
    picker.replaceChildren(
      h('div', { class: 'nmpt' }, s.nmPick),
      h('div', { class: 'nmgrid' }, [1, 2, 3, 4, 5, 6].map((v) => btn(dieSvg(v, 78), () => choose(v), 'nmdie'))),
      rb = btn(s.nmRandom, () => {
        // 🎲 랜덤: 큰 주사위가 위에서 숫자를 바꾸며 돌고, 아래 칸도 크게 반짝 → 멈추면 세 번 깜빡이고 결정
        rb.disabled = true;
        const btns = [...picker.querySelectorAll('.nmdie')], end = rnd(1, 6); let k = 0;
        const big = h('div', { class: 'nmroll' }); picker.querySelector('.nmpt').after(big); picker.classList.add('spin');
        const show = (v) => { btns.forEach((b, i) => b.classList.toggle('on', i === v - 1)); big.replaceChildren(dieSvg(v, 120)); big.classList.remove('pop'); void big.offsetWidth; big.classList.add('pop'); };
        const step = () => {
          const v = (k % 6) + 1; show(v); vibe.tap();
          if (++k < 12 + end) setTimeout(step, 45 + k * 9);
          else { let f = 0; const fl = () => { big.classList.toggle('hide', f % 2 === 0); btns[v - 1].classList.toggle('on', f % 2 === 1); if (++f < 6) setTimeout(fl, 110); else { vibe.strong(); setTimeout(() => { picker.classList.remove('spin'); choose(v); }, 200); } }; setTimeout(fl, 250); }
        };
        step();
      }, 'btn'));
    picker.style.display = 'flex';
  };

  const pick = () => {
    const used = [...active.values()].map((a) => a.color).concat(placed.map((p) => p.color));
    return C.players.find((c) => !used.includes(c)) || C.players[rnd(0, C.players.length - 1)];
  };
  const pos = (e) => { const r = cv.canvas.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };

  const cv = liveCanvas(body, (ctx, W, H) => {
    const now = performance.now(), tt = now / 1000;
    const anyHit = placed.some((d) => d.value === target);
    hint.textContent = !target ? '' : !placed.length ? s.nmHint : anyHit ? s.nmAgain : s.nmCont;
    if (target) {
      // 가운데 큰 숫자 (뽑을 때 톡 커졌다 작아짐)
      const k = Math.min(1, (now - pickedAt) / 350), pop = 1 + Math.sin(k * Math.PI) * 0.25;
      const S0 = Math.min(W, H) * 0.42 * pop, hits = placed.filter((d) => d.value === target).length;
      ctx.save(); ctx.globalAlpha = hits ? 0.5 + Math.sin(tt * 8) * 0.15 : 0.32;
      ctx.translate(W / 2, H / 2 - 10); drawDie(ctx, 0, 0, S0, target, hits ? '#FF3D5A' : '#FFD740'); ctx.restore();
      ctx.fillStyle = hits ? '#FF3D5A' : '#FFD740'; ctx.font = `900 ${Math.round(S0 * 0.22)}px sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.globalAlpha = 0.85; ctx.fillText(`🎯 ${target}`, W / 2, H / 2 - 10 - S0 * 0.5 - S0 * 0.16); ctx.globalAlpha = 1;
    }
    for (const d of placed) {
      const hit = d.value === target;
      ctx.save();
      if (hit) {
        const g = ctx.createRadialGradient(d.x, d.y, 20, d.x, d.y, 86); g.addColorStop(0, 'rgba(255,61,90,.8)'); g.addColorStop(1, 'rgba(255,61,90,0)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.arc(d.x, d.y, 86, 0, 7); ctx.fill();
      }
      ctx.globalAlpha = hit ? 1 : 0.75;
      ctx.beginPath(); ctx.arc(d.x, d.y, 47.5, 0, 7); ctx.fillStyle = d.color + '38'; ctx.fill();
      ctx.translate(d.x, d.y); const sc = hit ? 1.25 * (1 + Math.sin(tt * 6) * 0.05) : 0.95; ctx.scale(sc, sc);
      if (hit) ctx.rotate(Math.sin(tt * 9) * 0.1);
      drawDie(ctx, 0, 0, 64, d.value, hit ? '#FF3D5A' : d.color);
      ctx.restore();
      if (hit) {
        const lab = s.nmHit; ctx.font = '900 16px sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        const w = ctx.measureText(lab).width + 22;
        ctx.fillStyle = '#FF3D5A'; ctx.beginPath(); ctx.roundRect(d.x - w / 2, d.y + 52, w, 28, 14); ctx.fill();
        ctx.fillStyle = '#fff'; ctx.fillText(lab, d.x, d.y + 67);
      }
    }
    for (const a of active.values()) {
      const p = Math.min(1, (now - a.start) / HOLD);
      if (!a.ready && p >= 1) { a.ready = true; vibe.strong(); }
      ctx.beginPath(); ctx.arc(a.x, a.y, 50, 0, 7); ctx.fillStyle = a.color; ctx.fill();
      ctx.beginPath(); ctx.arc(a.x, a.y, 59.6, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * p);
      ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.strokeStyle = a.ready ? '#fff' : a.color; ctx.stroke();
      if (a.ready) { ctx.beginPath(); ctx.arc(a.x, a.y, 27.5, 0, 7); ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fill(); }
    }
  });
  body.append(hint, picker);
  const el = cv.canvas;
  el.addEventListener('pointerdown', (e) => {
    e.preventDefault(); if (!target) return;
    try { el.setPointerCapture(e.pointerId); } catch (_) { /* 무시 */ }
    active.set(e.pointerId, { ...pos(e), start: performance.now(), color: pick(), value: rnd(1, 6), ready: false });
    vibe.tap();
  });
  el.addEventListener('pointermove', (e) => { const a = active.get(e.pointerId); if (a) Object.assign(a, pos(e)); });
  const up = (e) => {
    const a = active.get(e.pointerId);
    if (!a) return;
    active.delete(e.pointerId);
    const now = performance.now(), held = now - a.start;
    if (held >= HOLD) { placed.push({ x: a.x, y: a.y, value: a.value, color: a.color }); if (a.value === target) { vibe.strong(); hitBuzz = now; } }
    else if (held < TAP) {
      // 두 번 톡톡: 당첨자가 있으면 새 숫자로 다음 판, 없으면 같은 숫자로 주사위만 지우고 이어서
      if (now - lastTap < DTAP && Math.hypot(a.x - lastPos.x, a.y - lastPos.y) < 60) { lastTap = 0; if (placed.some((d) => d.value === target)) newRound(); else { placed.length = 0; pickedAt = performance.now(); } vibe.strong(); }
      else { lastTap = now; lastPos = { x: a.x, y: a.y }; }
    }
  };
  el.addEventListener('pointerup', up);
  el.addEventListener('pointercancel', (e) => active.delete(e.pointerId));
  if (location.search.includes('debug')) window._nm = { get target() { return target; } }; // 테스트용
  newRound();
  return () => cv.stop();
}

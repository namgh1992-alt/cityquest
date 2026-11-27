// ===================== 태블릿(아이패드 가로) 터치 인터페이스 =====================
// - 기기를 보고 자동으로 켜져요 (⚙️ 화면 설정 또는 👆 버튼으로 바꿀 수 있어요)
// - 한 손가락: 살펴보기면 지도 이동, 도구를 고르면 칸 고르기 → ✅ 짓기로 확정
// - 두 손가락: 이동 · 벌리고 오므려 확대/축소 · 비틀어 회전
// - 길게 누르기: 그 칸 정보 보기 · 화면 오른쪽 카메라 버튼: 확대/축소/회전/처음 위치
var TOUCHUI = { on: false, multi: false, cancelDrag: false }; window.TOUCHUI = TOUCHUI;
(function () {
  const isTouchDev = () => (navigator.maxTouchPoints || 0) > 1 || matchMedia('(pointer: coarse)').matches || /iPad|Android|Mobi/i.test(navigator.userAgent);
  const pref = () => { try { return localStorage.getItem('cq_touch') || 'auto'; } catch (e) { return 'auto'; } };
  const want = () => { const p = pref(); return p === 'on' || (p === 'auto' && isTouchDev()); };

  // ---- DOM: 확정 바, 카메라 패드, 세로 화면 안내
  const cbar = document.createElement('div'); cbar.id = 'tConfirm';
  cbar.innerHTML = '<span id="tcInfo"></span><button id="tcOk">✅ 짓기</button><button id="tcNo">✕</button>';
  const pad = document.createElement('div'); pad.id = 'camPad';
  pad.innerHTML = '<button data-c="in" aria-label="확대">＋</button><button data-c="out" aria-label="축소">－</button><button data-c="l" aria-label="왼쪽으로 회전">⟲</button><button data-c="r" aria-label="오른쪽으로 회전">⟳</button><button data-c="tilt" aria-label="기울기">◢</button><button data-c="home" aria-label="처음 위치">⌂</button>';
  const rot = document.createElement('div'); rot.id = 'rotMsg'; rot.innerHTML = '<div>📱↻<br><b>태블릿을 가로로 돌려 주세요</b><br><small>시티 퀘스트는 가로 화면에서 가장 잘 보여요</small></div>';
  const tb = document.createElement('button'); tb.className = 'tbtn'; tb.id = 'bTouch'; tb.title = '터치 화면 모드';
  document.body.append(cbar, pad, rot);
  const top = document.getElementById('top'); const help = document.getElementById('bHelp'); if (top && help) top.insertBefore(tb, help);

  function apply() {
    TOUCHUI.on = want();
    document.body.classList.toggle('tab', TOUCHUI.on);
    tb.textContent = TOUCHUI.on ? '👆 터치' : '🖱️ 마우스';
    // 두 손가락 = 이동 + 확대 (회전은 비틀기로 따로 처리), 한 손가락 = 이동(살펴보기)
    controls.touches.TWO = TOUCHUI.on ? THREE.TOUCH.DOLLY_PAN : THREE.TOUCH.DOLLY_ROTATE;
    controls.panSpeed = TOUCHUI.on ? 1.15 : 1; controls.zoomSpeed = TOUCHUI.on ? 1.1 : 1;
    const li = [...document.querySelectorAll('#start li')].find(l => /마우스|손가락/.test(l.textContent));
    if (li) li.innerHTML = TOUCHUI.on ? '<b>한 손가락 끌기</b>: 지도 이동 · 도구를 고르면 칸을 눌러 고르고 <b>✅ 짓기</b> · <b>두 손가락</b>: 이동·벌려서 확대·비틀어 회전 · <b>길게 누르기</b>: 정보 보기'
      : '<b>마우스 왼쪽 끌기</b>: 지도 이동 / 도구를 고르면 설치 · <b>오른쪽 끌기</b>: 회전 · <b>휠</b>: 확대';
    if (typeof setTool === 'function' && typeof tool !== 'undefined' && tool) setTool(tool);
    // 좁은 태블릿 가로 화면에서는 오른쪽 패널을 접고 시작
    if (TOUCHUI.on && innerWidth < 1300 && !document.getElementById('side').classList.contains('hide')) document.getElementById('sideToggle').click();
    syncBadge(); window.dispatchEvent(new Event('resize'));
  }
  tb.onclick = () => { const next = TOUCHUI.on ? 'off' : 'on'; try { localStorage.setItem('cq_touch', next); } catch (e) { } apply(); toast(TOUCHUI.on ? '👆 터치 모드: 눌러서 고르고 ✅로 지어요.' : '🖱️ 마우스 모드로 바꿨어요.', ''); };

  // ---- 확정 바
  window.touchShowConfirm = function () {
    if (!PEND.length) return touchHideConfirm();
    const big = tool.kind === 'fac' && fsize(tool.fac) > 1;
    let ok = 0, cost = 0;
    if (big) { if (canPlace(PEND[0], tool)) { ok = 1; cost = costOf(PEND[0], tool); } }
    else for (const t of PEND) if (canPlace(t, tool)) { ok++; cost += costOf(t, tool); }
    const verb = tool.kind === 'bulldoze' ? '🚧 철거' : tool.kind === 'terra' ? '⛰️ 바꾸기' : '✅ 짓기';
    document.getElementById('tcOk').textContent = verb; document.getElementById('tcOk').disabled = !ok;
    document.getElementById('tcInfo').innerHTML = ok ? `${big ? '' : ok + '칸 · '}💰${fmt(cost)}${cost > S.money ? ' <em>예산 부족</em>' : ''}` : `<em>${(typeof placeIssue === 'function' && placeIssue(PEND[0].k, tool)) || '여기엔 지을 수 없어요'}</em>`;
    cbar.classList.add('show'); document.getElementById('tip').style.display = 'none';
  };
  window.touchHideConfirm = function () { cbar.classList.remove('show'); };
  window.touchConfirm = function () { if (!PEND.length) return; const sel = PEND; PEND = []; touchHideConfirm(); applySel(sel); updatePreview(); };
  document.getElementById('tcOk').onclick = touchConfirm;
  document.getElementById('tcNo').onclick = () => { PEND = []; touchHideConfirm(); updatePreview(); };

  // ---- 카메라 패드
  const off = new THREE.Vector3(); let anim = null;
  function camTo(fn, ms = 260) {
    const p0 = camera.position.clone(), t0 = controls.target.clone(); const r = fn(p0.clone(), t0.clone()); const t1 = performance.now();
    anim = () => { const k = Math.min(1, (performance.now() - t1) / ms), e = 1 - Math.pow(1 - k, 3);
      camera.position.lerpVectors(p0, r.p, e); controls.target.lerpVectors(t0, r.t, e); controls.update(); if (k < 1) requestAnimationFrame(anim); };
    requestAnimationFrame(anim);
  }
  const HOME = { p: camera.position.clone(), t: controls.target.clone() };
  pad.addEventListener('click', e => {
    const c = e.target.dataset && e.target.dataset.c; if (!c) return;
    camTo((p, t) => { off.copy(p).sub(t);
      if (c === 'in' || c === 'out') { const L = THREE.MathUtils.clamp(off.length() * (c === 'in' ? 0.72 : 1.38), controls.minDistance, controls.maxDistance); off.setLength(L); }
      if (c === 'l' || c === 'r') off.applyAxisAngle(new THREE.Vector3(0, 1, 0), c === 'l' ? Math.PI / 4 : -Math.PI / 4);
      if (c === 'tilt') { const s = new THREE.Spherical().setFromVector3(off); s.phi = s.phi > 0.75 ? 0.45 : 1.05; off.setFromSpherical(s); }
      if (c === 'home') return { p: HOME.p.clone(), t: HOME.t.clone() };
      return { p: t.clone().add(off), t };
    });
  });

  // ---- 두 손가락 비틀기 회전 + 멀티터치 중 칸 고르기 취소 + 길게 누르기 정보
  const cvs = renderer.domElement, pts = new Map(); let ang0 = null, lp = null;
  const angle = () => { const [a, b] = [...pts.values()]; return Math.atan2(b.y - a.y, b.x - a.x); };
  cvs.addEventListener('pointerdown', e => {
    if (e.pointerType === 'mouse') return; pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pts.size >= 2) { TOUCHUI.multi = true; if (dragA) { TOUCHUI.cancelDrag = true; dragA = null; dragSel = []; updatePreview(); } ang0 = angle(); clearTimeout(lp); lp = null; }
    else if (TOUCHUI.on) { const x = e.clientX, y = e.clientY; clearTimeout(lp);
      lp = setTimeout(() => { lp = null; if (pts.size !== 1) return; const ev = { clientX: x, clientY: y }; const t = pickTile(ev); if (!t) return;
        TOUCHUI.cancelDrag = true; dragA = null; dragSel = []; updatePreview(); if (navigator.vibrate) navigator.vibrate(15); inspect(t); }, 650); }
  }, true);
  cvs.addEventListener('pointermove', e => {
    if (!pts.has(e.pointerId)) return; const p = pts.get(e.pointerId);
    if (lp && Math.hypot(e.clientX - p.x, e.clientY - p.y) > 12) { clearTimeout(lp); lp = null; }
    if (pts.size < 2) return; pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    const a = angle(); let d = a - ang0; if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; ang0 = a;
    if (Math.abs(d) > 0.002) { off.copy(camera.position).sub(controls.target).applyAxisAngle(new THREE.Vector3(0, 1, 0), d); camera.position.copy(controls.target).add(off); controls.update(); }
  }, true);
  const up = e => { pts.delete(e.pointerId); clearTimeout(lp); lp = null; if (pts.size === 0) setTimeout(() => { TOUCHUI.multi = false; }, 0); if (pts.size < 2) ang0 = null; };
  cvs.addEventListener('pointerup', up, true); cvs.addEventListener('pointercancel', up, true);

  // ---- 사파리 확대/더블탭 확대 막기, 오른쪽 패널 배지
  document.addEventListener('gesturestart', e => e.preventDefault());
  document.addEventListener('dblclick', e => { if (TOUCHUI.on) e.preventDefault(); }, { passive: false });
  function syncBadge() { const b = document.getElementById('probBadge'), st = document.getElementById('sideToggle'); if (!b || !st) return;
    st.dataset.n = b.style.display === 'none' ? '' : b.textContent; }
  setInterval(syncBadge, 1500);
  matchMedia('(pointer: coarse)').addEventListener && matchMedia('(pointer: coarse)').addEventListener('change', apply);
  apply();
})();

// ===================== 예약 건설: 예산이 모자라면 골라 둔 칸을 예약해 두었다가 돈이 모이면 자동으로 지어요 =====================
var RESV_QUIET = false;
(function () {
  const Q = () => (S.resv = S.resv || []);
  const okKinds = ['road', 'rail', 'hwy', 'zone', 'fac', 'deco', 'tram'];
  const nameOf = tl => tl.kind === 'fac' ? (FAC[tl.fac].icon + ' ' + FAC[tl.fac].name) : tl.kind === 'zone' ? (ZONES[tl.zone].icon + ' ' + ZONES[tl.zone].name) : tl.kind === 'road' ? '🛣️ 도로' : tl.kind === 'rail' ? '🛤️ 철도' : tl.kind === 'hwy' ? '🛣️ 고속도로' : tl.kind === 'tram' ? '🚋 트램' : '🌳 꾸미기';
  const need = () => { let c = 0; for (const r of Q()) for (const k of r.keys) { const t = tiles[k]; if (t && canPlace(t, r.tool)) { c += costOf(t, r.tool); if (r.tool.kind === 'fac' && fsize(r.tool.fac) > 1) break; } } return c; };
  window.reserveBuild = function (sel, tl) {
    if (!okKinds.includes(tl.kind)) return false;
    const keys = sel.filter(t => canPlace(t, tl)).map(t => t.k); if (!keys.length) return false;
    const T = JSON.parse(JSON.stringify(tl));
    for (const r of Q()) r.keys = r.keys.filter(k => !keys.includes(k));
    S.resv = Q().filter(r => r.keys.length);
    S.resv.push({ tool: T, keys, debate: tl.kind === 'fac' && !!FAC[tl.fac].debate });
    draw(); chip();
    toast(`🕓 ${nameOf(T)} ${T.kind === 'fac' ? '' : keys.length + '칸 '}예약! 예산이 모이면 자동으로 지어요. (필요 💰${fmt(need())})`, '');
    return true;
  };
  function tryBuild() {
    if (!running || !S || !S.resv || !S.resv.length || modalOpen()) return;
    const r = S.resv[0]; const prev = tool;
    r.keys = r.keys.filter(k => tiles[k] && canPlace(tiles[k], r.tool));
    if (!r.keys.length) { S.resv.shift(); draw(); chip(); return; }
    const t0 = tiles[r.keys[0]], c = costOf(t0, r.tool);
    if (S.money < c) return;                                   // 순서대로: 앞의 예약부터
    if (r.debate) { S.resv.shift(); draw(); chip(); tool = r.tool; toast(`💰 예산이 모였어요! ${nameOf(r.tool)} 짓기 전에 주민 의견을 들어 봐요.`, 'good'); applySel([t0]); tool = prev; return; }
    let n = 0; const before = S.money;
    RESV_QUIET = true; tool = r.tool;
    try { const take = []; let m = S.money; for (const k of r.keys) { const t = tiles[k], cc = costOf(t, r.tool); if (m < cc) break; m -= cc; take.push(t); if (r.tool.kind === 'fac' && fsize(r.tool.fac) > 1) break; }
      applySel(take); n = take.length; } finally { RESV_QUIET = false; tool = prev; }
    r.keys = r.keys.filter(k => tiles[k] && canPlace(tiles[k], r.tool));
    if (!r.keys.length) S.resv.shift();
    if (before > S.money) toast(`🏗️ 예약해 둔 ${nameOf(r.tool)} ${r.tool.kind === 'fac' ? '' : n + '칸 '}을 지었어요! (💰${fmt(before - S.money)})`, 'good');
    draw(); chip();
  }
  setInterval(tryBuild, 600);
  // 예약 표시: 노란 점선 칸
  let mesh = null;
  function draw() {
    if (!mesh) { mesh = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.7, 1.7).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0xffc233, transparent: true, opacity: 0.42, depthWrite: false }), 600); mesh.renderOrder = 3; mesh.frustumCulled = false; scene.add(mesh); }
    const o = new THREE.Object3D(); let n = 0;
    for (const r of (S && S.resv) || []) for (const k of r.keys) { if (n >= 600) break; const t = tiles[k]; if (!t) continue;
      const sz = r.tool.kind === 'fac' && fsize(r.tool.fac) > 1 ? fsize(r.tool.fac) : 1;
      o.position.set(tileX(t.i) + (sz - 1), Math.max(0, tileH(t.i, t.j)) + 0.13, tileZ(t.j) + (sz - 1)); o.scale.set(sz, 1, sz); o.updateMatrix(); mesh.setMatrixAt(n++, o.matrix); if (sz > 1) break; }
    mesh.count = n; mesh.instanceMatrix.needsUpdate = true;
    const tt = performance.now(); mesh.material.opacity = 0.42;
  }
  setInterval(() => { if (mesh && mesh.count) mesh.material.opacity = 0.3 + 0.18 * Math.sin(performance.now() / 300); }, 60);
  // 상태줄 칩: 예약 수 · 필요 예산 (누르면 예약 목록·취소)
  const ch = document.createElement('button'); ch.className = 'tbtn'; ch.id = 'bResv'; ch.style.display = 'none';
  const ms = document.getElementById('sMoney'); if (ms && ms.parentElement) ms.parentElement.after(ch);
  function chip() { const q = (S && S.resv) || []; const n = q.reduce((a, r) => a + r.keys.length, 0);
    ch.style.display = q.length ? '' : 'none'; if (q.length) ch.innerHTML = `🕓 예약 ${q.length} · 💰${fmt(need())}`; }
  ch.onclick = () => {
    const q = S.resv || [];
    openModal(`<h2>🕓 예약한 건설</h2><p style="color:var(--sub)">예산이 모이면 위에서부터 차례대로 자동으로 지어요. 예산이 모자란 상태에서 짓기를 누르면 예약돼요.</p>
      ${q.map((r, i) => `<div class="card" style="display:flex;align-items:center;gap:10px;margin:8px 0"><b style="flex:1">${i + 1}. ${nameOf(r.tool)} ${r.tool.kind === 'fac' ? '' : '· ' + r.keys.length + '칸'}</b><span>💰${fmt(r.keys.reduce((a, k) => a + (tiles[k] && canPlace(tiles[k], r.tool) ? costOf(tiles[k], r.tool) : 0), 0) / (r.tool.kind === 'fac' && fsize(r.tool.fac) > 1 ? r.keys.length : 1))}</span><button class="btn" data-rc="${i}" style="background:#ffe1dc;color:#c0392b;border-radius:10px;padding:8px 14px">취소</button></div>`).join('') || '<p>예약이 없어요.</p>'}
      <div style="text-align:right;margin-top:10px"><button class="btn" id="rcAll" style="padding:10px 16px;border-radius:12px">모두 취소</button></div>`);
    document.querySelectorAll('[data-rc]').forEach(b => b.onclick = () => { S.resv.splice(+b.dataset.rc, 1); draw(); chip(); closeModal(); ch.onclick(); });
    const all = document.getElementById('rcAll'); if (all) all.onclick = () => { S.resv = []; draw(); chip(); closeModal(); };
  };
  setInterval(() => { if (S) { chip(); if (mesh && mesh.count !== (S.resv || []).reduce((a, r) => a + r.keys.length, 0)) draw(); } }, 2000);
})();

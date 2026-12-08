'use strict';
// DOM 대역 (검수 2회차 Q4): 브라우저 없이 프로토타입 HTML 의 인라인 script 를 node:vm 에서 실행해 화면 코드의 동작을 검사.
// 실제 배치·그리기는 흉내 내지 않음. id 요소·innerHTML 문자열·이벤트 처리기·저장소·타이머만 대역.
// *.test.js 가 아니라 테스트 목록에 잡히지 않음 (명령: node --test docs/80_gameplay/prototypes/tests/*.test.js)
const fs = require('node:fs');
const vm = require('node:vm');

function noopProxy() {
  const fn = function () { return proxy; };
  const proxy = new Proxy(fn, {
    get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : proxy),
    set: () => true,
    apply: () => proxy
  });
  return proxy;
}

class El {
  constructor(id, doc) {
    this.id = id; this._doc = doc;
    this.innerHTML = ''; this.textContent = ''; this.value = '';
    this.hidden = false; this.disabled = false;
    this._attrs = {}; this._cls = new Set(); this._h = {};
    this.style = { setProperty() {}, removeProperty() {} };
    this.children = []; this.parentNode = null;
    this.clientWidth = 300; this.clientHeight = 300; this.width = 0; this.height = 0;
  }
  get classList() {
    const s = this._cls;
    return {
      add: (...c) => c.forEach((x) => s.add(x)),
      remove: (...c) => c.forEach((x) => s.delete(x)),
      toggle: (c, on) => { const v = on === undefined ? !s.has(c) : !!on; if (v) s.add(c); else s.delete(c); return v; },
      contains: (c) => s.has(c)
    };
  }
  set className(v) { this._cls = new Set(String(v).split(/\s+/).filter(Boolean)); }
  get className() { return [...this._cls].join(' '); }
  setAttribute(k, v) { this._attrs[k] = String(v); }
  getAttribute(k) { return Object.prototype.hasOwnProperty.call(this._attrs, k) ? this._attrs[k] : null; }
  removeAttribute(k) { delete this._attrs[k]; }
  addEventListener(t, f) { (this._h[t] = this._h[t] || []).push(f); }
  removeEventListener() {}
  get firstChild() { return this.children[0] || null; }
  appendChild(c) { this.children.push(c); c.parentNode = this; return c; }
  removeChild(c) { this.children = this.children.filter((x) => x !== c); c.parentNode = null; return c; }
  closest() { return null; }
  getContext() { return noopProxy(); }
  getBoundingClientRect() { return { left: 0, top: 0, width: this.clientWidth, height: this.clientHeight, right: this.clientWidth, bottom: this.clientHeight }; }
  focus() {}
  fire(type, ev) {
    const e = Object.assign({ type, preventDefault() {}, stopPropagation() {}, target: this, button: 0, pointerId: 1 }, ev || {});
    (this._h[type] || []).forEach((f) => f.call(this, e));
    return e;
  }
  click(ev) { return this.fire('click', ev); }
}

// 인라인 script 를 순서대로 실행한 창 대역을 돌려줌
// opts.url: 'file:///x.html?seed=a' 처럼 / opts.storage: 미리 넣을 localStorage 내용 / opts.pointCell: elementFromPoint 가 돌려줄 칸 번호 규칙 / opts.globals: 추가 전역
function loadHtml(file, opts) {
  const o = opts || {};
  const html = fs.readFileSync(file, 'utf8');
  const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
  const url = new URL(o.url || 'file:///proto.html');
  const els = {};
  const doc = {
    _h: {},
    getElementById: (id) => els[id] || (els[id] = new El(id, doc)),
    querySelector: (sel) => els['qs:' + sel] || (els['qs:' + sel] = new El(sel, doc)),
    querySelectorAll: () => [],
    createElement: (tag) => new El(tag, doc),
    addEventListener(t, f) { (this._h[t] = this._h[t] || []).push(f); },
    // 내 판 칸 짚기: x = 칸 번호 (테스트가 clientX 에 칸 번호를 넣음)
    elementFromPoint: (x) => ({ closest: (sel) => (/my-board/.test(sel) && x >= 0 ? { getAttribute: () => String(x) } : null) }),
    hidden: false, visibilityState: 'visible'
  };
  for (const m of html.matchAll(/id="([^"]+)"/g)) doc.getElementById(m[1]);
  for (const m of html.matchAll(/<[^>]+id="([^"]+)"[^>]*\bhidden\b/g)) els[m[1]].hidden = true;
  const store = Object.assign({}, o.storage || {});
  const timers = [];
  const win = {
    document: doc,
    location: { search: url.search, hash: url.hash, href: url.href },
    localStorage: {
      getItem: (k) => (Object.prototype.hasOwnProperty.call(store, k) ? store[k] : null),
      setItem: (k, v) => { store[k] = String(v); },
      removeItem: (k) => { delete store[k]; }
    },
    setTimeout: (f, ms) => { timers.push({ f, ms }); return timers.length; },
    clearTimeout: (id) => { if (timers[id - 1]) timers[id - 1].f = null; },
    requestAnimationFrame: (f) => { win.__raf = f; return 1; },
    performance: { now: () => win.__now || 0 },
    matchMedia: () => ({ matches: false, addEventListener() {} }),
    devicePixelRatio: 1,
    _h: {},
    addEventListener(t, f) { (this._h[t] = this._h[t] || []).push(f); },
    fire(t, ev) { (this._h[t] || []).forEach((f) => f(Object.assign({ type: t, preventDefault() {}, pointerId: 1, button: 0 }, ev || {}))); },
    console
  };
  Object.assign(win, o.globals || {});   // opts.globals: 시험용 추가 전역 (예: AudioContext 대역, 검수 3회차 D5)
  win.window = win; win.globalThis = win; win.self = win;
  const ctx = vm.createContext(win);
  scripts.forEach((code, i) => vm.runInContext(code, ctx, { filename: file + '#script' + (i + 1) }));
  return {
    win, doc, el: (id) => doc.getElementById(id), store,
    // 쌓인 타이머를 차례로 실행 (재생 단계 등). 새로 생긴 타이머도 limit 까지 이어 실행
    // 그리기 틀 1회 실행 (t = 가짜 시계 ms). 화면 코드가 다음 틀을 다시 요청하는 구조라 마지막 요청을 부름
    frame(t) { win.__now = t; if (win.__raf) win.__raf(t); },
    flushTimers(limit) {
      let n = 0;
      while (timers.length && n < (limit || 100)) { const t = timers.shift(); n++; if (t.f) t.f(); }
      return n;
    },
    // 내 판 칸 탭 = pointerdown(판) → pointerup(창), 같은 칸에서 뗌
    tapCell(idx) {
      doc.getElementById('my-board').fire('pointerdown', { clientX: idx, clientY: 0, pointerId: 7 });
      win.fire('pointerup', { clientX: idx, clientY: 0, pointerId: 7 });
    }
  };
}

module.exports = { loadHtml, El };

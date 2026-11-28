/* 无浏览器的冒烟测试：用最小 DOM 桩跑 main.js 的渲染逻辑。
   运行（Windows，借用 Electron 自带的 Node）：
     $env:ELECTRON_RUN_AS_NODE=1
     & "E:\DeepSeek Harness\DeepSeek Harness.exe" tools/smoke.js
*/
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const ROOT = path.norm = path.resolve(__dirname, "..");
const dataJs = fs.readFileSync(path.join(ROOT, "src", "data.js"), "utf8");
const mainJs = fs.readFileSync(path.join(ROOT, "src", "main.js"), "utf8");

function makeEl(id) {
  const el = {
    id,
    innerHTML: "",
    textContent: "",
    hidden: false,
    dataset: {},
    style: {},
    scrollTop: 0,
    classList: { toggle() {}, add() {}, remove() {} },
    addEventListener() {},
    querySelectorAll() {
      return [];
    },
    closest() {
      return null;
    },
    focus() {},
  };
  return el;
}

const els = {};
const handlers = {};
const appEl = makeEl("app");
els.app = appEl;

const document = {
  getElementById(id) {
    if (!els[id]) els[id] = makeEl(id);
    return els[id];
  },
  addEventListener() {},
  createElement() {
    return makeEl("tmp");
  },
};

const sandbox = {
  window: {
    addEventListener(type, fn) {
      (handlers[type] = handlers[type] || []).push(fn);
    },
    scrollTo() {},
    location: { hash: "" },
  },
  document,
  location: { hash: "" },
  history: { length: 0, back() {} },
  setTimeout,
  console,
};
sandbox.window.location = sandbox.location;
sandbox.globalThis = sandbox;
sandbox.window.SP_DATA = undefined;

const ctx = vm.createContext(sandbox);
vm.runInContext(dataJs, ctx);
const D = sandbox.window.SP_DATA;

if (!D) throw new Error("data.js 没有挂载 window.SP_DATA");
console.log("数据规模:", JSON.stringify(D.meta.counts));

// 数据完整性
const problems = [];
D.covenants.forEach((c) => {
  ["name", "kind", "effect", "activate", "members", "cores", "rhythm", "positionTips", "strategies", "equipment"].forEach((k) => {
    if (c[k] === undefined || c[k] === null) problems.push(`${c.name} 缺字段 ${k}`);
  });
  if (!c.members.length && !c.noMembers) problems.push(`${c.name} 没有成员`);
  if (c.kind === "core" && !c.noMembers && c.rhythm.length !== 5) problems.push(`${c.name} 节奏表不是 5 段`);
  c.cores.forEach((m) => {
    if (!m.way) problems.push(`${c.name}/${m.name} 缺 way`);
  });
});
if (problems.length) {
  console.log("!! 数据问题:");
  problems.slice(0, 20).forEach((p) => console.log("   -", p));
} else {
  console.log("数据完整性: OK");
}

// 跑 main.js
vm.runInContext(mainJs, ctx);
const home = appEl.innerHTML;
if (!home || home.length < 500) throw new Error("首页没有渲染内容");
console.log("首页渲染:", home.length, "字符, 卡片数:", (home.match(/cov-card/g) || []).length);

function renderHash(hash) {
  sandbox.location.hash = hash;
  appEl.innerHTML = "";
  (handlers.hashchange || []).forEach((fn) => fn());
  return appEl.innerHTML;
}

// 26 张卡逐一渲染
let ok = 0;
D.covenants.forEach((c) => {
  const html = renderHash("#/card/" + encodeURIComponent(c.id));
  if (!html || html.length < 800) throw new Error(`卡片渲染为空: ${c.name}`);
  if (html.indexOf(c.name) < 0) throw new Error(`卡片标题缺失: ${c.name}`);
  if (c.kind === "core" && html.indexOf("回合节奏表") < 0) throw new Error(`缺节奏表: ${c.name}`);
  if (c.positionTips.length && html.indexOf("摆放要点") < 0) throw new Error(`缺摆放要点: ${c.name}`);
  if (/undefined|\[object Object\]|NaN/.test(html)) throw new Error(`渲染出现脏值: ${c.name}`);
  ok++;
});
console.log("卡片渲染:", ok, "/ 26 OK");

["#/core", "#/extra", "#/operators", "#/library"].forEach((h) => {
  const html = renderHash(h);
  if (!html || html.length < 150) throw new Error(`列表页渲染为空: ${h} (${html.length})`);
  if (/undefined|\[object Object\]|NaN/.test(html)) throw new Error(`列表页出现脏值: ${h}`);
  console.log("  ", h, html.length, "字符");
});
console.log("列表页渲染: OK");

// 干员列表在 #opList 里渲染
renderHash("#/operators");
const opList = document.getElementById("opList").innerHTML;
const opRows = (opList.match(/op-row/g) || []).length;
if (opRows !== D.operators.length) throw new Error(`干员列表数量不对: ${opRows}`);
console.log("干员列表:", opRows, "行 OK");

// 装备库 / 策略库的内容写在 #libBody 里，单独查
document.getElementById("libBody").innerHTML = "";
renderHash("#/library");
const eqBody = document.getElementById("libBody").innerHTML;
if (!eqBody || eqBody.indexOf("阶装备") < 0) throw new Error("装备库没有渲染");
if ((eqBody.match(/eq-item/g) || []).length < 70) throw new Error("装备数量不足 70");
console.log("装备库:", (eqBody.match(/eq-item/g) || []).length, "件 OK");

// 渲染后的 HTML 简单配平检查（div/section/button）
["#/core", "#/card/core_%E7%82%8E", "#/operators", "#/library"].forEach((h) => {
  const html = renderHash(h);
  const opened = (html.match(/<div\b/g) || []).length;
  const closed = (html.match(/<\/div>/g) || []).length;
  if (opened !== closed) throw new Error(`div 不配平 ${h}: ${opened} vs ${closed}`);
  const b1 = (html.match(/<button\b/g) || []).length;
  const b2 = (html.match(/<\/button>/g) || []).length;
  if (b1 !== b2) throw new Error(`button 不配平 ${h}: ${b1} vs ${b2}`);
});
console.log("标签配平: OK");
console.log("\n全部通过 ✅");

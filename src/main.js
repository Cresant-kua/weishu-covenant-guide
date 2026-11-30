/* 卫戍协议·规程 盟约流派指南 — 交互逻辑
   纯原生 JS，classic script（file:// 直接双击也能跑，不需要构建/服务器）。 */
(function () {
  "use strict";

  var D = window.SP_DATA;
  if (!D) {
    document.getElementById("app").innerHTML =
      '<div class="empty">数据文件 src/data.js 未加载，请确认文件完整。</div>';
    return;
  }

  var app = document.getElementById("app");
  var topTitle = document.getElementById("topTitle");
  var backBtn = document.getElementById("backBtn");
  var tabbar = document.getElementById("tabbar");

  var byId = {};
  D.covenants.forEach(function (c) { byId[c.id] = c; });
  var byName = {};
  D.covenants.forEach(function (c) { byName[c.name] = c; });

  /* ------------------------------------------------------------ 工具 */
  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // 效果文本：高亮 【盟约】 与 <条件> 段
  function fmtEffect(text) {
    var out = esc(text);
    out = out.replace(/【[^】]{1,8}】/g, function (m) {
      return '<span class="hl">' + m + "</span>";
    });
    out = out.replace(/&lt;([^&]{1,40}?)&gt;/g, function (m, inner) {
      return '<span class="evolve">‹' + inner + "›</span>";
    });
    return out;
  }

  function tierBadge(t) {
    if (!t) return "";
    var roman = ["", "Ⅰ", "Ⅱ", "Ⅲ", "Ⅳ", "Ⅴ", "Ⅵ"][t] || t;
    return '<span class="tier" data-t="' + t + '">' + roman + "</span>";
  }

  function firstSentence(text, max) {
    var s = String(text || "").split("\n")[0];
    s = s.replace(/[【】]/g, "");
    if (s.length > (max || 46)) s = s.slice(0, max || 46) + "…";
    return s;
  }

  function covChip(name, kind) {
    if (!byName[name]) return '<span class="chip">' + esc(name) + "</span>";
    var k = byName[name].kind;
    return (
      '<button class="chip ' +
      (k === "extra" ? "extra" : "on") +
      '" data-cov="' + esc(byName[name].id) + '">' +
      esc(name) +
      "</button>"
    );
  }

  function panel(title, bodyHtml, badge) {
    return (
      '<section class="panel"><h3>' +
      esc(title) +
      (badge ? '<span class="badge-est">' + esc(badge) + "</span>" : "") +
      "</h3>" +
      bodyHtml +
      "</section>"
    );
  }

  /* ------------------------------------------------------------ 列表页 */
  function renderCovenantList(kind) {
    var list = D.covenants.filter(function (c) { return c.kind === kind; });
    var isCore = kind === "core";
    var html = "";
    html +=
      '<div class="hero"><h1>' +
      (isCore
        ? "先选一条<em>阵营大盟约</em>，围绕它构筑"
        : "再挑几条<em>特质小盟约</em>，挂在大盟约上") +
      "</h1><p>" +
      (isCore
        ? "10 条核心盟约对应 10 个阵营。点进去能看到「第几回合该叠到什么程度」和「谁负责叠、站哪里」。"
        : "16 条附加盟约只要求 2~3 名在场，是主盟约之外的第二个层数来源。") +
      "</p></div>";

    if (isCore) {
      var m = D.meta.counts;
      html +=
        '<div class="stats">' +
        '<div class="stat"><b>' + m.operators + "</b><span>干员</span></div>" +
        '<div class="stat"><b>' + m.core + "</b><span>核心盟约</span></div>" +
        '<div class="stat"><b>' + m.extra + "</b><span>附加盟约</span></div>" +
        '<div class="stat"><b>' + m.equipment + "</b><span>装备</span></div>" +
        "</div>";
      html +=
        '<div class="note">' + esc(D.meta.disclaimer) + "</div>";

      // 全站最重要的一句话：先把「经济竞速线」立起来，再谈阵容
      html +=
        '<div class="laws">' +
        '<div class="laws-title">开局先记住三句话</div>' +
        '<ol>' +
        "<li><b>第 4 回合前定主盟约。</b>钱一旦分散在两条盟约上，两边都激活不了。</li>" +
        "<li><b>第 6 回合前凑够 3 名在场。</b>激活晚一回合，后面每回合都在亏层数的复利。</li>" +
        "<li><b>第 11 回合前凑到 6 名不同成员。</b>质变没吃到，14 回合的 BOSS 基本打不动。</li>" +
        "</ol>" +
        '<div class="laws-foot">剩下的都是细节：谁负责叠、站哪里、挂哪条特质。顺序反了就会「一直在查表，但每局还是暴毙」。</div>' +
        "</div>";
    }

    html +=
      '<div class="section-head"><h2>' +
      (isCore ? "阵营流派卡" : "特质小盟约") +
      '</h2><span class="sub">' + list.length + " 条</span></div>";
    html += '<div class="grid-covenant">';
    list.forEach(function (c, i) {
      html +=
        '<button class="cov-card' + (isCore ? "" : " is-extra") + '" data-cov="' + esc(c.id) + '">' +
        '<span class="cov-rank">' + String(i + 1).padStart(2, "0") + "</span>" +
        '<span class="cov-name">' + esc(c.name) + "</span>" +
        '<span class="cov-meta"><span>激活 ' + c.activate + " 名</span><span>" +
        (c.noMembers ? "无专属成员" : "成员 " + c.members.length) + "</span></span>" +
        '<span class="cov-hook">' + esc(firstSentence(c.effect, 40)) + "</span>" +
        "</button>";
    });
    html += "</div>";

    if (isCore) {
      html +=
        '<div class="footer-note">数据：' +
        '<a href="' + esc(D.meta.sourceUrl) + '" target="_blank" rel="noopener">' + esc(D.meta.source) + "</a>" +
        "<br />共 " + D.meta.counts.operators + " 名干员 · " + D.meta.counts.covenants + " 条盟约 · " +
        D.meta.counts.equipment + " 件装备 · " + D.meta.counts.strategies + " 条策略。" +
        "节奏表为教学向估算，不伪装成精确模拟。非官方工具，仅供学习交流。" +
        '<br /><button class="text-btn" data-about="1">关于这个工具 · 迭代史与数据说明 ›</button>' +
        "</div>";
    }
    app.innerHTML = html;
    topTitle.textContent = isCore ? "阵营流派卡" : "特质小盟约";
    setTab(isCore ? "core" : "extra");
    backBtn.hidden = true;
  }

  /* ------------------------------------------------------------ 详情页 */
  function renderCard(id) {
    var c = byId[id];
    if (!c) { location.hash = "#/core"; return; }
    var isCore = c.kind === "core";
    var hasMembers = !c.noMembers && c.members.length > 0;
    var html = '<div class="card-detail">';

    // —— 顶部
    html +=
      '<div class="card-hero' + (isCore ? "" : " top-extra") + '">' +
      '<div class="kicker' + (isCore ? "" : " blue") + '">' +
      (isCore ? "核心盟约 / 阵营流派卡" : "附加盟约 / 特质") +
      "</div>" +
      "<h1>" + esc(c.name) + "</h1>" +
      '<div class="facts">' +
      '<span class="chip on">激活人数 ' + c.activate + "</span>" +
      '<span class="chip">' + (hasMembers ? "成员 " + c.members.length : "无专属成员") + "</span>" +
      (c.cores.length ? '<span class="chip">叠层核心 ' + c.cores.length + "</span>" : "") +
      (isCore ? '<span class="chip">质变 ' + (c.evolveCount || 6) + " 名不同</span>" : "") +
      "</div>" +
      '<span class="hero-mark" aria-hidden="true">' + esc(c.name.slice(0, 1)) + "</span>" +
      "</div>";

    // —— 1 效果
    html += panel("盟约效果与激活条件", '<div class="effect">' + fmtEffect(c.effect) + "</div>");

    // —— 2 节奏（仅核心盟约给五段节奏表；附加盟约给「什么时候挂」）
    if (c.noMembers) {
      html += panel(
        "这条盟约没有专属成员",
        '<div class="effect">它靠「精锐状态」凑人数：任何干员的精锐形态都能计入，<b>不看它属于哪个阵营</b>。' +
          "\n所以它不需要你专门留位置，需要的是把已有主力升到精锐——前期别为了它拆阵容。</div>"
      );
    } else if (isCore) {
      var rows = "";
      c.rhythm.forEach(function (r) {
        rows +=
          '<div class="rhythm-row">' +
          '<div class="rhythm-head">' +
          '<span class="r-phase">' + esc(r.phase) + "</span>" +
          '<span class="r-round">第 ' + esc(r.range) + " 回合</span>" +
          '<span class="r-goal">' + esc(r.goal) + "</span>" +
          "</div>" +
          "<ul>" + r.points.map(function (p) { return "<li>" + esc(p) + "</li>"; }).join("") + "</ul>" +
          "</div>";
      });
      html += panel("回合节奏表（14~15 回合）", '<div class="rhythm">' + rows + "</div>", "估算");
    } else {
      var cores = c.homeCores || [];
      var body = '<div class="effect">';
      body += "【" + esc(c.name) + "】只要 <b>" + c.activate + "</b> 名在场就激活，不需要专门为它凑人头。";
      if (cores.length) {
        body += "\n它的人主要长在这些核心盟约的成员身上：" +
          cores.map(function (x) { return "【" + x.name + "】" + x.count + " 人"; }).join("、") +
          "。走上面这些主盟约时，它基本是「顺手带上」的第二层来源。";
      }
      body += "</div>";
      html += panel("什么时候挂上它", body);
    }

    // —— 3 叠层核心
    if (hasMembers && c.cores.length) {
      var coreHtml = '<div class="core-list">';
      c.cores.forEach(function (m) {
        var cap = "";
        if (m.capRound) cap = m.capRound + '<small>层/回合上限</small>';
        else if (m.capBattle) cap = m.capBattle + '<small>层/场上限</small>';
        else if (m.amount) cap = "+" + m.amount + '<small>层/次</small>';
        else cap = "—";
        coreHtml +=
          '<div class="core-row">' +
          '<div class="core-name">' + esc(m.name) + tierBadge(m.tier) + "</div>" +
          '<div class="core-cap">' + cap + "</div>" +
          '<div class="core-way"><b>' + esc(m.way) + "</b> · " + esc(m.wayHint) + "</div>" +
          (m.trait ? '<div class="core-trait">' + fmtEffect(m.trait) + "</div>" : "") +
          "</div>";
      });
      coreHtml += "</div>";
      html += panel("叠层核心干员", coreHtml);
    } else if (hasMembers) {
      html += panel("叠层核心干员", '<div class="empty">这个盟约没有专职叠层成员，层数主要靠外部装备/策略补。</div>');
    }

    // —— 4 摆放
    if (hasMembers && c.positionTips.length) {
      var pHtml = "";
      c.positionTips.forEach(function (p) {
        pHtml +=
          '<div class="pos-item">' +
          '<div class="pos-head">' + esc(p.name) + tierBadge(p.tier) +
          '<span class="pos-tag">' + esc(p.position) + "</span></div>" +
          '<div class="pos-hint">' + esc(p.hint) + "</div>" +
          '<div class="pos-trait">原文：' + fmtEffect(p.trait) + "</div>" +
          "</div>";
      });
      html += panel("摆放要点（位置不对 = 白板）", pHtml);
    } else if (hasMembers) {
      html += panel(
        "摆放要点",
        '<div class="empty">本盟约的成员没有「位置不对就叠不了层」的特质，站位只要常规：把输出放安全位、把阻挡放前面。</div>'
      );
    }

    // —— 5 搭配小盟约 / 所属核心
    if (isCore) {
      if (c.pairs.length) {
        html += panel(
          "搭哪些小盟约",
          '<div class="pos-trait" style="margin:0 0 8px">这些特质在本盟约成员身上出现得最多——抓人时顺手就能凑，不用专门为它拆阵容。</div>' +
            '<div class="search-hints">' +
            c.pairs
              .map(function (p) {
                return covChip(p.name) +
                  (p.count > 1
                    ? '<span style="align-self:center;font-size:11px;color:var(--muted)">' + p.count + " 人同现</span>"
                    : "");
              })
              .join("") +
            "</div>"
        );
      }
    } else if ((c.homeCores || []).length) {
      html += panel(
        "主要挂在哪些阵营卡上",
        '<div class="search-hints">' + c.homeCores.map(function (p) { return covChip(p.name); }).join("") + "</div>"
      );
    }

    // —— 6 策略
    if (c.strategies.length) {
      var sHtml = "";
      c.strategies.forEach(function (s) {
        sHtml +=
          '<div class="strat">' +
          '<div class="strat-head"><span class="strat-name">' + esc(s.name) + "</span>" +
          '<span class="strat-who">' + esc(s.who) + "</span>" +
          '<span class="strat-hp">生命 ' + s.hp + "</span></div>" +
          '<div class="strat-eff">' + esc(s.effect) + "</div>" +
          (s.unlock ? '<div class="strat-unlock">解锁：' + esc(s.unlock) + "</div>" : "") +
          "</div>";
      });
      html += panel("开局策略（以角色命名）", sHtml);
    } else if (isCore) {
      html += panel("开局策略", '<div class="empty">没有直接点名本盟约的策略，去「装备·策略」页翻全部 ' +
        D.meta.counts.strategies + " 条。</div>");
    }

    // —— 7 输出终端 + 关联装备
    var tHtml = "";
    if (c.terminals.length) {
      tHtml += '<div class="mini-grid">' +
        c.terminals.map(function (n) {
          var op = D.operators.filter(function (o) { return o.name === n; })[0];
          return '<button class="mini" data-op="' + esc(n) + '">' + esc(n) + tierBadge(op && op.tier) + "</button>";
        }).join("") + "</div>";
      tHtml += '<div class="pos-trait" style="margin-top:8px">这些是 Ⅴ~Ⅵ 阶成员：11 回合之后能不能打穿，主要看它们有没有成型。</div>';
    } else if (hasMembers) {
      tHtml += '<div class="empty">本盟约没有 Ⅴ 阶以上成员，输出靠其他盟约的终端。</div>';
    }
    if (tHtml) html += panel("输出终端（高阶级成员）", tHtml);

    if (c.equipment.length) {
      var eHtml = "";
      c.equipment.forEach(function (e) {
        eHtml +=
          '<div class="eq-item">' +
          '<div class="eq-head">' + esc(e.name) +
          '<span class="chip" style="font-size:10.5px;padding:1px 6px">' + e.tier + " 阶</span>" +
          '<span class="eq-price">' + e.price + " 资金</span></div>" +
          '<div class="eq-eff">' + esc(e.effect.split("\n")[0]) + "</div>" +
          "</div>";
      });
      html += panel(
        "关联装备（" + (c.equipmentAxes || []).join(" / ") + "）",
        eHtml,
        "关键词匹配"
      );
    }

    // —— 8 全部成员
    if (hasMembers) {
      var mHtml = '<div class="mini-grid">' +
        c.members.map(function (m) {
          return '<button class="mini" data-op="' + esc(m.name) + '">' + esc(m.name) + tierBadge(m.tier) + "</button>";
        }).join("") + "</div>";
      html += panel("全部成员（" + c.members.length + " 人）", mHtml);
    }

    html += "</div>";
    app.innerHTML = html;
    topTitle.textContent = c.name + (isCore ? " · 阵营卡" : " · 特质");
    backBtn.hidden = false;
    tabbar.querySelectorAll(".tab").forEach(function (t) {
      t.classList.toggle("active", t.dataset.tab === (isCore ? "core" : "extra"));
    });
    window.scrollTo(0, 0);
  }

  /* ------------------------------------------------------------ 干员页 */
  var opFilter = "";

  function renderOperators() {
    var list = D.operators.slice().sort(function (a, b) {
      return (a.tier || 9) - (b.tier || 9) || a.name.localeCompare(b.name, "zh");
    });
    var html =
      '<div class="hero"><h1>干员检索：谁<em>负责叠层</em>，一眼看清</h1>' +
      "<p>143 名参战干员，按阶级排序。点名字看它的盟约、特质原文和叠层方式。</p></div>" +
      '<input class="search-field" id="opSearch" type="search" placeholder="按名字 / 盟约筛选，例如：空弦、乌萨斯" value="' +
      esc(opFilter) + '" />' +
      '<div class="list-toolbar" id="tierFilter">' +
      '<button class="chip on" data-tier="0">全部</button>' +
      [1, 2, 3, 4, 5, 6].map(function (t) {
        return '<button class="chip" data-tier="' + t + '">' + tierBadge(t) + " 阶</button>";
      }).join("") +
      "</div>" +
      '<div class="op-list" id="opList"></div>';
    app.innerHTML = html;
    topTitle.textContent = "干员检索";
    setTab("operators");
    backBtn.hidden = true;

    var tierSel = 0;
    function paint() {
      var q = opFilter.trim();
      var shown = list.filter(function (o) {
        if (tierSel && o.tier !== tierSel) return false;
        if (!q) return true;
        if (o.name.indexOf(q) >= 0) return true;
        return o.covenants.some(function (c) { return c.indexOf(q) >= 0; });
      });
      var box = document.getElementById("opList");
      if (!shown.length) {
        box.innerHTML = '<div class="empty">没有匹配的干员，换个关键词试试。</div>';
        return;
      }
      box.innerHTML = shown
        .map(function (o) {
          return (
            '<button class="op-row" data-op="' + esc(o.name) + '">' +
            '<span><span class="op-name">' + esc(o.name) + tierBadge(o.tier) + "</span>" +
            '<span class="op-covs">' + o.covenants.map(esc).join(" · ") + "</span></span>" +
            '<span class="chip" style="font-size:11px">' + esc(o.way) + "</span>" +
            "</button>"
          );
        })
        .join("");
    }
    paint();

    var input = document.getElementById("opSearch");
    input.addEventListener("input", function () { opFilter = input.value; paint(); });
    document.getElementById("tierFilter").addEventListener("click", function (e) {
      var b = e.target.closest("[data-tier]");
      if (!b) return;
      tierSel = Number(b.dataset.tier);
      this.querySelectorAll(".chip").forEach(function (c) { c.classList.toggle("on", c === b); });
      paint();
    });
  }

  /* ------------------------------------------------------------ 装备·策略 */
  var libTab = "equipment";

  function renderLibrary() {
    var html =
      '<div class="hero"><h1>装备与开局策略：<em>细节库</em></h1>' +
      "<p>装备 70 件、策略 61 条。先看流派卡，拿不准再来这里查具体数值。</p></div>" +
      '<div class="list-toolbar" id="libTab">' +
      '<button class="chip on" data-lib="equipment">装备 ' + D.equipment.length + "</button>" +
      '<button class="chip" data-lib="strategies">策略 ' + D.strategies.length + "</button>" +
      "</div>" +
      '<div id="libBody"></div>';
    app.innerHTML = html;
    topTitle.textContent = "装备 · 策略";
    setTab("library");
    backBtn.hidden = true;

    function paint() {
      var body = document.getElementById("libBody");
      if (libTab === "equipment") {
        var byTier = {};
        D.equipment.forEach(function (e) { (byTier[e.tier] = byTier[e.tier] || []).push(e); });
        body.innerHTML = Object.keys(byTier)
          .sort()
          .map(function (t) {
            return (
              '<div class="section-head"><h2>' + t + " 阶装备</h2><span class=\"sub\">" + byTier[t].length + " 件</span></div>" +
              '<div class="panel">' +
              byTier[t]
                .map(function (e) {
                  return (
                    '<div class="eq-item"><div class="eq-head">' + esc(e.name) +
                    '<span class="eq-price">' + e.price + " 资金</span></div>" +
                    '<div class="eq-eff">' + fmtEffect(e.effect) + "</div>" +
                    (e.desc ? '<div class="pos-trait">' + esc(e.desc.split("\n")[0]) + "</div>" : "") +
                    "</div>"
                  );
                })
                .join("") +
              "</div>"
            );
          })
          .join("");
      } else {
        body.innerHTML =
          '<div class="panel">' +
          D.strategies
            .map(function (s) {
              return (
                '<div class="strat"><div class="strat-head"><span class="strat-name">' + esc(s.name) +
                '</span><span class="strat-who">' + esc(s.who) + "</span>" +
                '<span class="strat-hp">生命 ' + s.hp + "</span></div>" +
                '<div class="strat-eff">' + fmtEffect(s.effect) + "</div>" +
                (s.unlock ? '<div class="strat-unlock">解锁：' + esc(s.unlock) + "</div>" : "") +
                "</div>"
              );
            })
            .join("") +
          "</div>";
      }
    }
    paint();
    document.getElementById("libTab").addEventListener("click", function (e) {
      var b = e.target.closest("[data-lib]");
      if (!b) return;
      libTab = b.dataset.lib;
      this.querySelectorAll(".chip").forEach(function (c) { c.classList.toggle("on", c === b); });
      paint();
    });
  }

  /* ------------------------------------------------------------ 搜索 */
  var searchMask = document.getElementById("searchMask");
  var searchInput = document.getElementById("searchInput");
  var searchResults = document.getElementById("searchResults");
  var searchHints = document.getElementById("searchHints");

  function openSearch() {
    searchMask.hidden = false;
    searchHints.innerHTML = ["空弦", "乌萨斯", "炎", "叠层"].map(function (k) {
      return '<button class="chip" data-hint="' + k + '">' + k + "</button>";
    }).join("") +
      D.covenants.slice(0, 4).map(function (c) { return covChip(c.name); }).join("");
    runSearch("");
    setTimeout(function () { searchInput.focus(); }, 60);
  }
  function closeSearch() { searchMask.hidden = true; searchInput.value = ""; }

  function runSearch(q) {
    q = (q || "").trim();
    if (!q) {
      searchResults.innerHTML = '<div class="empty">输入干员名、盟约名、装备名任意关键词</div>';
      return;
    }
    var ops = D.operators.filter(function (o) {
      return o.name.indexOf(q) >= 0 || o.covenants.some(function (c) { return c.indexOf(q) >= 0; });
    }).slice(0, 8);
    var covs = D.covenants.filter(function (c) { return c.name.indexOf(q) >= 0; });
    var eqs = D.equipment.filter(function (e) { return e.name.indexOf(q) >= 0; });
    var html = "";
    if (covs.length) {
      html += '<div class="section-head"><h2>盟约</h2></div><div class="search-hints">' +
        covs.map(function (c) { return covChip(c.name); }).join("") + "</div>";
    }
    if (ops.length) {
      html += '<div class="section-head"><h2>干员</h2></div><div class="op-list">' +
        ops.map(function (o) {
          return '<button class="op-row" data-op="' + esc(o.name) + '">' +
            '<span><span class="op-name">' + esc(o.name) + tierBadge(o.tier) + "</span>" +
            '<span class="op-covs">' + o.covenants.map(esc).join(" · ") + "</span></span>" +
            '<span class="chip" style="font-size:11px">' + esc(o.way) + "</span></button>";
        }).join("") + "</div>";
    }
    if (eqs.length) {
      html += '<div class="section-head"><h2>装备</h2></div><div class="panel">' +
        eqs.slice(0, 6).map(function (e) {
          return '<div class="eq-item"><div class="eq-head">' + esc(e.name) +
            '<span class="eq-price">' + e.price + " 资金</span></div>" +
            '<div class="eq-eff">' + esc(e.effect.split("\n")[0]) + "</div></div>";
        }).join("") + "</div>";
    }
    if (!html) html = '<div class="empty">没搜到「' + esc(q) + "」</div>";
    searchResults.innerHTML = html;
  }

  /* ------------------------------------------------------------ 干员详情弹层 */
  var opMask = document.getElementById("opMask");
  var opSheet = document.getElementById("opSheet");
  var aboutMask = document.getElementById("aboutMask");

  function openAbout() {
    var a = document.getElementById("aboutSrc");
    if (a) a.href = D.meta.sourceUrl;
    aboutMask.hidden = false;
  }
  function closeAbout() { aboutMask.hidden = true; }

  function openOperator(name) {
    var op = D.operators.filter(function (o) { return o.name === name; })[0];
    if (!op) return;
    var covCards = op.covenants.map(function (c) { return byName[c]; }).filter(Boolean);
    var html =
      '<div class="sheet-top"><h2>' + esc(op.name) + "</h2>" + tierBadge(op.tier) +
      '<button class="close-x" data-close="op">×</button></div>' +
      '<div class="search-hints">' + op.covenants.map(function (c) { return covChip(c); }).join("") + "</div>" +
      '<div class="kv"><b>叠层方式</b><span>' + esc(op.way) + " —— " + esc(op.wayHint) + "</span></div>" +
      (op.amount ? '<div class="kv"><b>每次叠层</b><span>+' + op.amount + " 层</span></div>" : "") +
      (op.capRound ? '<div class="kv"><b>每回合上限</b><span>' + op.capRound + " 层</span></div>" : "") +
      (op.capBattle ? '<div class="kv"><b>每场上限</b><span>' + op.capBattle + " 层</span></div>" : "") +
      (op.position ? '<div class="kv"><b>位置敏感</b><span>' + esc(op.position) + "：" + esc(op.positionHint) + "</span></div>" : "") +
      '<div class="kv"><b>特质·常态</b><span>' + fmtEffect(op.trait) + "</span></div>" +
      (op.traitElite ? '<div class="kv"><b>特质·精锐</b><span>' + fmtEffect(op.traitElite) + "</span></div>" : "") +
      (covCards.length
        ? '<div class="kv"><b>所属阵营</b><span>' +
          covCards.map(function (c) {
            return '<button class="text-btn" data-cov="' + esc(c.id) + '">去【' + esc(c.name) + "】卡 ›</button>";
          }).join(" ") + "</span></div>"
        : "");
    opSheet.innerHTML = html;
    opMask.hidden = false;
    opSheet.scrollTop = 0;
  }
  function closeOperator() { opMask.hidden = true; }

  /* ------------------------------------------------------------ 路由 */
  function setTab(name) {
    tabbar.querySelectorAll(".tab").forEach(function (t) {
      t.classList.toggle("active", t.dataset.tab === name);
    });
  }

  function route() {
    var h = location.hash.replace(/^#\/?/, "");
    var parts = h.split("/");
    if (parts[0] === "card" && parts[1]) {
      renderCard(decodeURIComponent(parts[1]));
    } else if (parts[0] === "extra") {
      renderCovenantList("extra");
    } else if (parts[0] === "operators") {
      renderOperators();
    } else if (parts[0] === "op" && parts[1]) {
      // 干员直链：#/op/空弦
      renderOperators();
      openOperator(decodeURIComponent(parts[1]));
    } else if (parts[0] === "library") {
      renderLibrary();
    } else {
      renderCovenantList("core");
    }
    closeSearch();
  }

  /* ------------------------------------------------------------ 事件 */
  document.addEventListener("click", function (e) {
    var cov = e.target.closest("[data-cov]");
    if (cov) {
      location.hash = "#/card/" + encodeURIComponent(cov.dataset.cov);
      closeSearch();
      return;
    }
    var op = e.target.closest("[data-op]");
    if (op) { openOperator(op.dataset.op); return; }

    var hint = e.target.closest("[data-hint]");
    if (hint) { searchInput.value = hint.dataset.hint; runSearch(hint.dataset.hint); return; }

    var close = e.target.closest("[data-close]");
    if (close) {
      var which = close.dataset.close;
      if (which === "about") closeAbout();
      else closeOperator();
      return;
    }

    if (e.target.closest("[data-about]")) { openAbout(); return; }

    if (e.target === searchMask) { closeSearch(); return; }
    if (e.target === opMask) { closeOperator(); return; }
    if (e.target === aboutMask) { closeAbout(); return; }
  });

  tabbar.addEventListener("click", function (e) {
    var b = e.target.closest(".tab");
    if (!b) return;
    location.hash = "#/" + b.dataset.tab;
  });

  backBtn.addEventListener("click", function () {
    if (location.hash.indexOf("#/card/") === 0) {
      var c = byId[decodeURIComponent(location.hash.split("/")[2] || "")];
      location.hash = "#/" + (c && c.kind === "extra" ? "extra" : "core");
    } else if (history.length > 1) {
      history.back();
    } else {
      location.hash = "#/core";
    }
  });

  document.getElementById("searchBtn").addEventListener("click", openSearch);
  document.getElementById("searchClose").addEventListener("click", closeSearch);
  searchInput.addEventListener("input", function () { runSearch(searchInput.value); });

  window.addEventListener("hashchange", route);
  route();
})();

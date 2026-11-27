"""H22: 言い換えで内容が保たれているかを、人が20組照合する画面を作る（手元でだけ開く。git・公開ポータルに載せない）。

- 入力: data/derived/paraphrases.jsonl、data/raw/works.jsonl、data/derived/sample.csv
- 20組を探索用から無作為に選ぶ（正解づけ用の80本は除く。乱数の種 20261125）
- 出力: data/derived/para_check_tool.html。答えは「CSV を書き出す」で para_check_<名前>_<日付>.csv
- 使い方: python3 code/12_para_check_tool.py && open data/derived/para_check_tool.html
"""
import csv, json, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.textnorm import normalize  # noqa: E402

N = 20
TEMPLATE = r"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>言い換えの照合（H22）</title><style>
:root{--bg:#f7f7f5;--panel:#fff;--ink:#1d1d1b;--muted:#6b6b66;--line:#deddd8;--accent:#2f5d8a;--yes:#2e7d4f;--no:#9a3b30;--q:#8a6d1f;--done:#e7f0e9}
@media (prefers-color-scheme:dark){:root{--bg:#171716;--panel:#22221f;--ink:#ecebe6;--muted:#a3a29b;--line:#3a3935;--accent:#7fb0de;--yes:#6cc28f;--no:#e08a7f;--q:#d9b65c;--done:#24352a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.7 system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif}
header{display:flex;gap:12px;align-items:center;padding:10px 16px;border-bottom:1px solid var(--line);background:var(--panel);position:sticky;top:0;flex-wrap:wrap}.grow{flex:1}
button{font:inherit;border:1px solid var(--line);background:var(--panel);color:var(--ink);border-radius:8px;padding:6px 12px;cursor:pointer}
button.sel.y{background:var(--yes);color:#fff;border-color:var(--yes)}button.sel.n{background:var(--no);color:#fff;border-color:var(--no)}button.sel.u{background:var(--q);color:#fff;border-color:var(--q)}
input[type=text]{font:inherit;padding:5px 8px;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink);width:9em}
main{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:16px;max-width:1400px;margin:0 auto}@media (max-width:900px){main{grid-template-columns:1fr}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px 20px}.card h2{font-size:14px;color:var(--muted);margin:0 0 8px}
.card p{white-space:pre-wrap;font-size:16px;line-height:1.85;margin:0}#ans{grid-column:1/-1}.status{font-size:13px;color:var(--muted)}
textarea{width:100%;min-height:56px;font:inherit;padding:8px;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink)}
#grid{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}#grid button{min-width:2.6em;padding:2px 6px;font-size:12px}#grid button.done{background:var(--done)}#grid button.cur{outline:2px solid var(--accent)}
</style></head><body>
<header><b>言い換えの照合（H22）</b><label class="status">名前 <input id="who" type="text"></label><span class="status" id="prog"></span><span class="grow"></span>
<button id="prev">← 前</button><button id="next">次 →</button><button id="export">CSV を書き出す</button></header>
<main><section class="card"><h2 id="pos"></h2><h2>元の要旨</h2><p id="a"></p></section><section class="card"><h2>&nbsp;</h2><h2>言い換えた要旨</h2><p id="b"></p></section>
<section class="card" id="ans"><b>内容（主張・手法・データ・対象・数値・結果）は保たれているか</b>
<div style="display:flex;gap:6px;margin:8px 0"><button data-v="1" class="y">保たれている</button><button data-v="0" class="n">変わった・抜けた・足された</button><button data-v="?" class="u">判断できない</button></div>
<div class="status">文体（言い回し・強調・宣伝語）が変わるのは問題ない。内容が変わったら、どこが変わったかをメモに書く。キー: 1 / 0 / ? と → ←。</div>
<textarea id="memo" placeholder="変わった箇所など"></textarea><div id="grid"></div></section></main>
<script>
const P = __PAIRS__; const STORE = "h22-paracheck-v1"; let st = {i:0, who:"", a:{}};
try { const s = JSON.parse(localStorage.getItem(STORE)||"null"); if (s) st = Object.assign(st, s); } catch(e) {}
const save = () => { try { localStorage.setItem(STORE, JSON.stringify(st)); } catch(e) {} };
const $ = s => document.querySelector(s); const cur = () => st.a[P[st.i].id] || (st.a[P[st.i].id] = {});
function render(){ const p = P[st.i], a = cur(); $("#pos").textContent = `${st.i+1} / ${P.length}`; $("#a").textContent = p.orig; $("#b").textContent = p.para;
  document.querySelectorAll("#ans button[data-v]").forEach(b => b.classList.toggle("sel", a.ok === b.dataset.v)); $("#memo").value = a.memo || "";
  $("#prog").textContent = `回答済み ${P.filter(p => (st.a[p.id]||{}).ok).length} / ${P.length}`; $("#who").value = st.who || "";
  const g = $("#grid"); g.innerHTML = ""; P.forEach((p,k) => { const b = document.createElement("button"); b.textContent = k+1;
    b.className = ((st.a[p.id]||{}).ok ? "done " : "") + (k===st.i ? "cur" : ""); b.onclick = () => go(k); g.appendChild(b); }); }
function go(k){ st.i = Math.max(0, Math.min(P.length-1, k)); save(); render(); window.scrollTo(0,0); }
document.querySelectorAll("#ans button[data-v]").forEach(b => b.onclick = () => { const a = cur(); a.ok = a.ok === b.dataset.v ? "" : b.dataset.v; save(); render(); });
$("#memo").oninput = e => { cur().memo = e.target.value; save(); }; $("#who").oninput = e => { st.who = e.target.value.trim(); save(); };
$("#prev").onclick = () => go(st.i-1); $("#next").onclick = () => go(st.i+1);
document.addEventListener("keydown", e => { if (["TEXTAREA","INPUT"].includes(e.target.tagName)) return;
  if (e.key === "ArrowRight") return go(st.i+1); if (e.key === "ArrowLeft") return go(st.i-1);
  const m = {"1":"1","0":"0","?":"?","/":"?"}[e.key]; if (m) { cur().ok = m; save(); render(); } });
const cell = v => { v = v == null ? "" : String(v); return /[",\n]/.test(v) ? '"' + v.replace(/"/g,'""') + '"' : v; };
$("#export").onclick = () => { const rows = ["openalex_id,ok,memo", ...P.map(p => { const a = st.a[p.id]||{}; return [p.id, a.ok, a.memo].map(cell).join(","); })];
  const d = new Date(), ymd = d.getFullYear() + String(d.getMonth()+1).padStart(2,"0") + String(d.getDate()).padStart(2,"0");
  const el = document.createElement("a"); el.href = URL.createObjectURL(new Blob(["﻿" + rows.join("\n") + "\n"], {type:"text/csv"}));
  el.download = `para_check_${st.who || "noname"}_${ymd}.csv`; el.click(); };
render();
</script></body></html>"""


def main():
    smp = {r["openalex_id"]: r for r in csv.DictReader(open(ROOT / "data/derived/sample.csv"))}
    para = {}
    for line in open(ROOT / "data/derived/paraphrases.jsonl"):
        r = json.loads(line)
        if r["text"]:
            para[r["openalex_id"]] = r["text"]
    cand = sorted(i for i in para if smp.get(i, {}).get("split") == "explore" and not smp[i]["label_set"])
    rng = random.Random(20261125); rng.shuffle(cand)
    pick = cand[:N]
    works = {}
    for line in open(ROOT / "data/raw/works.jsonl"):
        w = json.loads(line)
        if w["openalex_id"] in pick:
            works[w["openalex_id"]] = w
    pairs = [{"id": i, "orig": normalize(works[i]["abstract"]), "para": para[i]} for i in pick]
    js = json.dumps(pairs, ensure_ascii=False).replace("</", "<\\/")
    out = ROOT / "data/derived/para_check_tool.html"
    out.write_text(TEMPLATE.replace("__PAIRS__", js))
    (ROOT / "data/derived/para_check_ids.txt").write_text("\n".join(pick) + "\n")
    print(f"{out} を書いた（{len(pairs)} 組）")


if __name__ == "__main__":
    main()

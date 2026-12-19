# Copyright 2026 Ricardo Diaz
# SPDX-License-Identifier: Apache-2.0 (see LICENSE and NOTICE; in a project, _kit/LICENSE and _kit/NOTICE)
"""report_view.py — one HTML panel with every project's weekly report and inbox (see reports/README.md, "Panel").

Reads, for each repo folder given: its newest reports/YYYY-Www.md (status, sections, questions and answers)
and its inbox/inbox.md. Writes one self-contained HTML page with two tabs, Reports and Inbox, that opens in
any browser. The repo stays the source of truth: the page is a view, rebuilt each week.

Answering from the page: each question has a box and each report an "Approve" button. In a plain browser the
page offers "Copy answers" (paste them into the report's pull request). Published as a Claude Artifact with the
`db` capability, the page saves answers and approvals there, and an agent copies them into the report on its
branch (and sets "status: final" only for approved reports) — steps in reports/README.md.

Run from the root of the OS that reviews the reports (the repos listed in its _meta/projects.md):
  python -I _tools/report_view.py . ../project-a ../project-b=https://github.com/o/r/pull/9 [--out panel.html] [--title T]
                                  [--lang en|es] [--notes notes.json]
  PATH=URL links that repo's report to its pull request. Default output: reports/panel.html (do not commit it).
  --lang   language of the page's own words, report headings and standard questions (default en).
  --notes  optional JSON written by an agent in the owner's language, from the reports only:
           {"<repo folder name>": {"summary": "one short paragraph", "points": ["3 to 5 key points"]}}.
           Shown first on each card; the repo's raw facts stay below, folded.
Standard library only. Exit 0, or 2 if a folder does not exist.
"""
import html
import json
import re
import sys
from pathlib import Path

REPORT = re.compile(r"^\d{4}-W\d{2}\.md$")
STRINGS = {
    "en": {"lang": "en", "waiting1": "question waiting for an answer", "waitingN": "questions waiting for an answer",
           "reports": "Reports", "inbox": "Inbox", "final": "final", "draft": "draft", "approved": "approved", "none": "no report",
           "inInbox": "in inbox", "noReport": "No report yet in reports/.", "questions": "Questions", "hint": "Suggested from the project's chats", "noQuestions": "No questions.",
           "approve": "Approve report", "approvedBtn": "Approved", "copy": "Copy answers", "pr": "Pull request", "more": "more",
           "details": "Details from the repo", "summary": "Summary", "empty": "Every inbox is empty.",
           "cols": ["Repo", "Date", "Area", "Type", "What"], "saved": "Saved", "notSaved": "Not saved: ",
           "approvedLocal": "Approved here: copy the answers and set status: final in the pull request",
           "approvedSaved": "Approved and saved", "copied": "Copied", "copyBlocked": "Copy blocked: select the text in the boxes",
           "modeLocal": "The repository is the source of truth: this page is a view. Answers typed here stay in this browser until you copy them into the report's pull request.",
           "modeDb": "Answers and approvals are saved here. Ask Claude to apply the panel's answers (or wait for the weekly task): it writes them into each report on its pull request and marks approved reports final.",
           "sections": {}, "questionsMap": [], "types": {}},
    "es": {"lang": "es", "waiting1": "pregunta esperando respuesta", "waitingN": "preguntas esperando respuesta",
           "reports": "Informes", "inbox": "Inbox", "final": "definitivo", "draft": "borrador", "approved": "aprobado", "none": "sin informe",
           "inInbox": "en el inbox", "noReport": "Todavía no hay informe en reports/.", "questions": "Preguntas", "hint": "Sugerido a partir de los chats del proyecto", "noQuestions": "Sin preguntas.",
           "approve": "Aprobar informe", "approvedBtn": "Aprobado", "copy": "Copiar respuestas", "pr": "Pull request", "more": "más",
           "details": "Detalle del repo", "summary": "Resumen", "empty": "Todos los inbox están vacíos.",
           "cols": ["Repo", "Fecha", "Área", "Tipo", "Qué"], "saved": "Guardado", "notSaved": "No se guardó: ",
           "approvedLocal": "Aprobado aquí: copia las respuestas y cambia a status: final en el pull request",
           "approvedSaved": "Aprobado y guardado", "copied": "Copiado", "copyBlocked": "No se pudo copiar: selecciona el texto de los cuadros",
           "modeLocal": "El repositorio es la fuente de verdad: esta página es una vista. Lo que escribas aquí queda en este navegador hasta que lo copies al pull request del informe.",
           "modeDb": "Tus respuestas y aprobaciones quedan guardadas aquí. Pídele a Claude que pase las respuestas del panel (o espera la tarea semanal): las escribe en cada informe, en su pull request, y marca como definitivos los que aprobaste.",
           "sections": {"Merged": "Lo que se fusionó", "Problems opened": "Problemas nuevos", "Problems still open (blockers)": "Bloqueos abiertos",
                        "Problems closed": "Problemas cerrados", "Decisions": "Decisiones", "Learnings": "Aprendizajes", "State": "Estado", "Projects summary": "Resumen de proyectos"},
           "questionsMap": [
               ["^What did you learn this week that the OS should know\\? One line each\\.$", "¿Qué aprendiste esta semana que el OS deba saber? Una línea por aprendizaje."],
               ["^What do you need from the OS next week: a decision, a priority, help\\?$", "¿Qué necesitas del OS la próxima semana: una decisión, una prioridad, ayuda?"],
               ["^`(.+)` was opened this week: what does it need from the OS\\?$", "`$1` se abrió esta semana: ¿qué necesita del OS?"],
               ["^What did you learn this week that the main repo should know\\? One line each\\.$", "¿Qué aprendiste esta semana que el OS deba saber? Una línea por aprendizaje."],
               ["^What do you need from the main repo next week: a decision, a priority, help\\?$", "¿Qué necesitas del OS la próxima semana: una decisión, una prioridad, ayuda?"],
               ["^Which piece of work did you do the same way as before this week\\? Name it: done twice, it can become a skill or a script\\.$", "¿Qué trabajo hiciste esta semana igual que una vez anterior? Nómbralo: hecho dos veces, puede volverse una skill o un script."],
               ["^Nothing was merged this week: what got in the way\\?$", "No se fusionó nada esta semana: ¿qué lo frenó?"],
               ["^`(.+)` is still open \\((.+) days\\): what would unblock it, or should it be dropped\\?$", "`$1` sigue abierto ($2 días): ¿qué lo desbloquearía, o lo descartamos?"],
               ["^`(.+)` was opened this week: what does it need from the main repo\\?$", "`$1` se abrió esta semana: ¿qué necesita del OS?"]],
           "types": {"task": "tarea", "idea": "idea", "follow-up": "seguimiento"}},
}
INBOX = re.compile(r"^- (\d{4}-\d{2}-\d{2}) \[([^\]]+)\] \(([a-z-]+)\) (.+)$")
QUESTION = re.compile(r"^(\d+)\. (.+)$")


def parse_report(text):
    """Report markdown -> {title, status, sections: [{name, items}], questions: [{q, a, hint if suggested}]}."""
    out = {"title": "", "status": "none", "sections": [], "questions": []}
    section = None
    for line in text.splitlines():
        s = line.strip()
        if line.startswith("# ") and not out["title"]:
            out["title"] = line[2:].strip()
        elif s.startswith("status: "):
            out["status"] = s.split(":", 1)[1].strip()
        elif line.startswith("## "):
            section = line[3:].strip()
            if not section.startswith("Questions"):
                out["sections"].append({"name": section, "items": []})
        elif section and section.startswith("Questions"):
            m = QUESTION.match(s)
            if m:
                out["questions"].append({"q": m.group(2), "a": ""})
            elif s.startswith("Suggested from the project's chats:") and out["questions"]:
                if s.split(":", 1)[1].strip():
                    out["questions"][-1]["hint"] = s.split(":", 1)[1].strip()
            elif s.startswith("Answer:") and out["questions"]:
                out["questions"][-1]["a"] = s.split(":", 1)[1].strip()
        elif section and s.startswith("- ") and out["sections"]:
            out["sections"][-1]["items"].append(s[2:])
    return out


def read_repo(arg):
    path, _, pr = arg.partition("=")
    root = Path(path).resolve()
    if not root.is_dir():
        raise FileNotFoundError(path)
    reports = sorted(p for p in (root / "reports").glob("*.md") if REPORT.match(p.name)) if (root / "reports").is_dir() else []
    report = None
    if reports:
        report = parse_report(reports[-1].read_text(encoding="utf-8"))
        report["week"] = reports[-1].stem
        report["pr"] = pr if pr.startswith("https://") else ""
    inbox = []
    p = root / "inbox" / "inbox.md"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            m = INBOX.match(line)
            if m:
                inbox.append({"date": m.group(1), "area": m.group(2), "type": m.group(3), "text": m.group(4)})
    return {"repo": root.name, "report": report, "inbox": inbox}


def render(data, title, lang="en", notes=None):
    t = STRINGS.get(lang, STRINGS["en"])
    data = dict(data, t=t, notes=notes or {})
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    return PAGE.replace("__LANG__", t["lang"]).replace("__TITLE__", html.escape(title)).replace("__DATA__", payload)


def main(argv):
    opts, repos = {"--out": None, "--title": None, "--lang": "en", "--notes": None}, []
    i = 0
    while i < len(argv):
        if argv[i] in opts:
            opts[argv[i]] = argv[i + 1]
            i += 2
            continue
        repos.append(argv[i])
        i += 1
    try:
        data = {"repos": [read_repo(a) for a in (repos or ["."])]}
    except FileNotFoundError as e:
        print(f"folder not found: {e}")
        return 2
    notes = json.loads(Path(opts["--notes"]).read_text(encoding="utf-8")) if opts["--notes"] else {}
    lang = opts["--lang"] if opts["--lang"] in STRINGS else "en"
    title = opts["--title"] or ("Panel semanal" if lang == "es" else "Weekly panel")
    target = Path(opts["--out"] or "reports/panel.html")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(render(data, title, lang, notes), encoding="utf-8")
    print(target.as_posix())
    return 0


PAGE = r"""<!DOCTYPE html>
<html lang="__LANG__"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<meta name="claude:search" content="A weekly panel of project reports and inboxes. Each project shows what moved, its blockers, decisions and learnings, and questions with a box to answer each one and a button to approve the report. A second tab lists the captured inbox lines by area and type, like a control room status board.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#16191c);--ink:light-dark(#111416,#eef1f3);--panel:light-dark(#d5dbe0,#22272b);--soft:light-dark(#eef1f3,#1d2124);--line:light-dark(#b9c1c8,#3a4248);--mute:light-dark(#4b555d,#a9b3bb);--red:#e8251a;--ok:light-dark(#0b7a3b,#4fd18b)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
h1,h2,h3{font-family:"Inter Tight",Inter,sans-serif;line-height:1.05;margin:0}
h1{font-size:clamp(32px,5vw,48px)}h2{font-size:24px}h3{font-size:16px;margin:14px 0 4px}
.band{padding:clamp(20px,4vw,48px) max(5vw,16px)}.top{background:var(--panel)}
.wrap{max-width:1240px;margin:0 auto}
.read{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,3fr);gap:24px;align-items:end;margin-top:18px}
.big{font:700 clamp(56px,10vw,104px)/1 "Inter Tight",sans-serif}.big.alarm{color:var(--red)}
.strips{display:grid;gap:6px}.strip{display:flex;justify-content:space-between;gap:12px;background:var(--bg);padding:10px 14px;border-radius:6px}
.tabs{display:flex;gap:8px;margin-top:22px;flex-wrap:wrap}
button{font:600 16px Inter,sans-serif;min-height:44px;padding:0 18px;border-radius:6px;border:2px solid var(--ink);background:var(--bg);color:var(--ink);cursor:pointer}
button[aria-selected=true],button.go{background:var(--ink);color:var(--bg)}button:focus-visible,textarea:focus-visible{outline:3px solid var(--red);outline-offset:2px}
button:disabled{opacity:.5;cursor:default}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));gap:20px}
.card{background:var(--soft);border-radius:8px;padding:20px}
.head{display:flex;justify-content:space-between;gap:12px;align-items:baseline;flex-wrap:wrap}
.tag{font-size:13px;font-weight:600;padding:2px 10px;border-radius:99px;border:1.5px solid currentColor}
.tag.draft{color:var(--red)}.tag.final{color:var(--ok)}.tag.none{color:var(--mute)}
ul{margin:0;padding-left:20px}li{margin:2px 0}.mute{color:var(--mute)}
.q{border-top:1px solid var(--line);padding-top:12px;margin-top:12px}
textarea{width:100%;min-height:64px;font:16px/1.4 Inter,sans-serif;padding:10px;border-radius:6px;border:1.5px solid var(--line);background:var(--bg);color:var(--ink);margin-top:6px}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:14px}
a{color:inherit}.lead{font-size:17px;margin:0 0 8px}summary{cursor:pointer;color:var(--mute);padding:4px 0}.note{font-size:13px}
table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:13px;color:var(--mute)}
@media(max-width:700px){.read{grid-template-columns:minmax(0,1fr)}}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:6em}.stack td::before{content:attr(data-l);float:inline-start;width:5.5em;margin-inline-start:-6em;color:var(--mute)}}
</style></head><body>
<section class="band top"><div class="wrap">
<h1 id="title">__TITLE__</h1>
<div class="read"><div><div class="big" id="open">0</div><div id="openlbl"></div></div><div class="strips" id="strips"></div></div>
<div class="tabs" role="tablist"><button id="t-rep" role="tab" aria-selected="true"></button><button id="t-inb" role="tab" aria-selected="false"></button></div>
</div></section>
<section class="band"><div class="wrap">
<div id="rep" class="grid"></div>
<div id="inb" hidden></div>
<p class="note mute" id="mode"></p>
</div></section>
<script id="data" type="application/json">__DATA__</script>
<script>
{
const D=JSON.parse(document.getElementById('data').textContent);const T=D.t,N=D.notes||{};
const tq=q=>{for(const [a,b] of T.questionsMap){const m=new RegExp(a);if(m.test(q))return q.replace(m,b);}return q;};
const ts=n=>T.sections[n]||n;
document.getElementById('t-rep').textContent=T.reports;document.getElementById('t-inb').textContent=T.inbox;document.getElementById('mode').textContent=T.modeLocal;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const url=u=>/^https:\/\//.test(u||'')?u:'';
const key=r=>r.repo+'_'+(r.report?r.report.week:'');
const state={};let db=null;
for(const r of D.repos){if(r.report)state[key(r)]={answers:r.report.questions.map(q=>q.a||''),approved:r.report.status==='final',saved:''};}
const unanswered=()=>D.repos.reduce((n,r)=>n+(r.report?state[key(r)].answers.filter(a=>!a.trim()).length:0),0);
function top(){
 const n=unanswered();const o=document.getElementById('open');o.textContent=n;o.classList.toggle('alarm',n>0);
 document.getElementById('openlbl').textContent=n===1?T.waiting1:T.waitingN;
 document.getElementById('strips').innerHTML=D.repos.map(r=>{const s=r.report?(state[key(r)].approved?'final':'draft'):'none';
  const lbl={final:T.final,draft:T.draft,none:T.none}[s]||s;
  return `<div class="strip"><b>${esc(r.repo)}</b><span><span class="tag ${s==='final'?'final':s==='none'?'none':'draft'}">${esc(lbl)}</span> · ${r.inbox.length} ${esc(T.inInbox)}</span></div>`}).join('');
}
function card(r){
 if(!r.report)return `<article class="card"><div class="head"><h2>${esc(r.repo)}</h2><span class="tag none">${esc(T.none)}</span></div><p class="mute">${esc(T.noReport)}</p></article>`;
 const p=r.report,k=key(r),st=state[k];
 const li=a=>a.map(i=>`<li>${esc(i)}</li>`).join('');
 let secs=p.sections.map(s=>`<h3>${esc(ts(s.name))}</h3><ul>${li(s.items.slice(0,5))}</ul>${s.items.length>5?`<details><summary>${s.items.length-5} ${esc(T.more)}</summary><ul>${li(s.items.slice(5))}</ul></details>`:''}`).join('');
 const nt=N[r.repo];
 if(nt&&(nt.summary||(nt.points||[]).length))secs=`<h3>${esc(T.summary)}</h3>${nt.summary?`<p class="lead">${esc(nt.summary)}</p>`:''}${(nt.points||[]).length?`<ul>${li(nt.points)}</ul>`:''}<details><summary>${esc(T.details)}</summary>${secs}</details>`;
 const qs=p.questions.map((q,i)=>`<div class="q"><label for="a-${esc(k)}-${i}"><b>${i+1}.</b> ${esc(tq(q.q))}</label>${q.hint?`<p class="mute">${esc(T.hint)}: ${esc(q.hint)}</p>`:''}<textarea id="a-${esc(k)}-${i}" data-k="${esc(k)}" data-i="${i}">${esc(st.answers[i])}</textarea></div>`).join('');
 const pr=url(p.pr);
 return `<article class="card"><div class="head"><h2>${esc(r.repo)} · ${esc(p.week)}</h2><span class="tag ${st.approved?'final':'draft'}" id="s-${esc(k)}">${esc(st.approved?T.approved:T.draft)}</span></div>
 ${secs}<h3>${esc(T.questions)}</h3>${qs||`<p class="mute">${esc(T.noQuestions)}</p>`}
 <div class="row"><button class="go" data-ap="${esc(k)}" ${st.approved?'disabled':''}>${esc(st.approved?T.approvedBtn:T.approve)}</button><button data-cp="${esc(k)}">${esc(T.copy)}</button>${pr?`<a href="${esc(pr)}">${esc(T.pr)}</a>`:''}<span class="note mute" id="m-${esc(k)}">${esc(st.saved)}</span></div></article>`;
}
function inbox(){
 const rows=D.repos.flatMap(r=>r.inbox.map(x=>({...x,repo:r.repo})));
 if(!rows.length)return `<p class="mute">${esc(T.empty)}</p>`;const c=T.cols;
 return `<div class="scroll"><table class="stack"><thead><tr>${c.map(h=>`<th>${esc(h)}</th>`).join('')}</tr></thead><tbody>${rows.map(x=>`<tr><td data-l="${esc(c[0])}">${esc(x.repo)}</td><td data-l="${esc(c[1])}">${esc(x.date)}</td><td data-l="${esc(c[2])}">${esc(x.area)}</td><td data-l="${esc(c[3])}">${esc(T.types[x.type]||x.type)}</td><td data-l="${esc(c[4])}">${esc(x.text)}</td></tr>`).join('')}</tbody></table></div>`;
}
function draw(){document.getElementById('rep').innerHTML=D.repos.map(card).join('');document.getElementById('inb').innerHTML=inbox();top();}
const timers={};
async function save(k,msg){const st=state[k];st.saved=msg||'';const m=document.getElementById('m-'+k);
 if(!db){if(m)m.textContent=msg||'';return;}
 try{await db.doc('answers/'+k).set({answers:st.answers,approved:st.approved,updated:new Date().toString()});if(m)m.textContent=msg||T.saved;}
 catch(e){if(m)m.textContent=T.notSaved+(e&&e.message||'error');}}
document.addEventListener('input',e=>{const t=e.target;if(!t.dataset||t.dataset.k===undefined)return;const k=t.dataset.k;state[k].answers[+t.dataset.i]=t.value;top();
 clearTimeout(timers[k]);timers[k]=setTimeout(()=>save(k,db?T.saved:''),800);});
document.addEventListener('click',async e=>{const b=e.target.closest('button');if(!b)return;
 if(b.id==='t-rep'||b.id==='t-inb'){const rep=b.id==='t-rep';document.getElementById('rep').hidden=!rep;document.getElementById('inb').hidden=rep;
  document.getElementById('t-rep').setAttribute('aria-selected',rep);document.getElementById('t-inb').setAttribute('aria-selected',!rep);return;}
 if(b.dataset.ap){const k=b.dataset.ap;state[k].approved=true;b.disabled=true;b.textContent=T.approvedBtn;const s=document.getElementById('s-'+k);s.textContent=T.approved;s.className='tag final';top();await save(k,db?T.approvedSaved:T.approvedLocal);}
 if(b.dataset.cp){const k=b.dataset.cp,r=D.repos.find(x=>key(x)===k);const txt=r.report.questions.map((q,i)=>`${i+1}. ${q.q}\n   Answer: ${state[k].answers[i]}`).join('\n\n')+(state[k].approved?'\n\nstatus: final':'');
  try{await navigator.clipboard.writeText(txt);document.getElementById('m-'+k).textContent=T.copied;}catch(_){document.getElementById('m-'+k).textContent=T.copyBlocked;}}
});
draw();
(async()=>{try{const c=window.claude;if(!c||!c.use)return;db=await c.use('db');if(!db)return;
 document.getElementById('mode').textContent=T.modeDb;
 for(const r of D.repos){if(!r.report)continue;const k=key(r);try{const s=await db.doc('answers/'+k).get();if(s.exists){const d=s.data();state[k].answers=state[k].answers.map((a,i)=>(d.answers&&d.answers[i])||a);state[k].approved=!!d.approved||state[k].approved;}}catch(_){}}
 draw();}catch(_){}})();
}
</script></body></html>
"""

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

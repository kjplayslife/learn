# House look for interactive pages

Every interactive page this plugin builds uses this base, so the pages look like one family and no time goes into inventing a style. Paste the CSS as it is, set `--h` once, and build the page from the parts below. Add CSS only for something the parts cannot do.

**Pick the starting accent once per project** by changing `--h` (a hue angle). Use the same number in every page of the project. Red 25 · orange 55 · yellow 90 · green 150 · teal 195 · blue 255 · purple 300 · pink 350. Choose one that suits the subject; avoid red for anything where red reads as "danger". It is only the starting point: the settings panel below lets the user change it.

```css
:root{
  --h:255;
  color-scheme:light dark;
  --bg:light-dark(#fafafb,#1c1c1e);--card:light-dark(#fff,#29292b);--sunk:light-dark(#f4f4f5,#343437);
  --ink:light-dark(#1c1c1e,#fafafb);--soft:light-dark(#6b6b6e,#a1a1a3);--line:light-dark(#e4e4e6,#49494b);--line-strong:light-dark(#d4d4d5,#58585a);
  --accent:light-dark(oklch(.50 .19 var(--h)),oklch(.80 .14 var(--h)));--accent-ink:#fff;
  --accent-soft:light-dark(oklch(.955 .03 var(--h)),oklch(.30 .07 var(--h)));
  --btn:linear-gradient(135deg,oklch(.60 .20 var(--h)),oklch(.44 .17 var(--h)));
  --btn-line:light-dark(oklch(.50 .19 var(--h)),oklch(.55 .19 var(--h)));
  --bar:linear-gradient(90deg,light-dark(oklch(.72 .15 var(--h)),oklch(.80 .12 var(--h))),light-dark(oklch(.50 .19 var(--h)),oklch(.60 .19 var(--h))));
  --good:light-dark(#15803d,#7fe0a2);--good-soft:light-dark(#e6f6ec,#0f3a22);--bad:light-dark(#9a5b00,#f5c26b);--bad-soft:light-dark(#fff3d6,#3d2c0c);
  --font:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
}
*{box-sizing:border-box}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.5 var(--font);zoom:var(--zoom,1)}
.wrap{max-width:760px;margin:0 auto;padding:20px 16px 60px;display:flex;flex-direction:column;gap:16px}
header{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:8px}
h1,h2,h3{font-weight:600;line-height:1.2;letter-spacing:-.02em;margin:0;text-wrap:balance}
h1{font-size:28px}h2{font-size:22px}h3{font-size:17px}
p{margin:0}b{font-weight:600}a{color:var(--accent)}
.soft{color:var(--soft)}.small{font-size:14.5px}.center{text-align:center;justify-content:center}
.row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}.spread{justify-content:space-between}
[hidden]{display:none!important}

button{font:inherit;font-weight:500;border:1px solid var(--line-strong);background:var(--card);color:var(--ink);padding:10px 14px;border-radius:8px;cursor:pointer}
button:hover{border-color:var(--accent)}
button:focus-visible,select:focus-visible,input:focus-visible,a:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
button.primary{background:var(--btn);color:var(--accent-ink);border-color:var(--btn-line);font-weight:600}
button.on{background:var(--accent-soft);border-color:var(--accent);color:var(--accent)}
button.big{font-size:20px;padding:14px 22px}
button.ghost{border-color:transparent;background:transparent;color:var(--soft)}
select,input,textarea{font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink)}

.tabs{display:flex;gap:6px;flex-wrap:wrap}.tabs button{flex:1 1 auto;min-width:110px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:18px;display:flex;flex-direction:column;gap:12px}
.chip{display:inline-block;font-size:12px;line-height:1.4;font-weight:600;padding:2px 8px;border-radius:8px;background:var(--accent-soft);color:var(--accent)}
.chip.good{background:var(--good-soft);color:var(--good)}.chip.bad{background:var(--bad-soft);color:var(--bad)}
.note{border-left:4px solid var(--accent);background:var(--sunk);padding:10px 12px;border-radius:0 8px 8px 0}
.note.good{border-color:var(--good);background:var(--good-soft)}.note.bad{border-color:var(--bad);background:var(--bad-soft)}

ol.steps{margin:0;padding:0;list-style:none}
ol.steps li{display:flex;justify-content:space-between;gap:12px;padding:8px 0;border-bottom:1px solid var(--line)}
ol.steps li:last-child{border-bottom:0}
ol.steps .t{color:var(--soft);font-variant-numeric:tabular-nums;white-space:nowrap}
.clock{font-weight:600;letter-spacing:-.02em;font-size:68px;line-height:1.2;font-variant-numeric:tabular-nums;text-align:center}
.bar{height:8px;border-radius:8px;background:var(--accent-soft);overflow:hidden}
.bar i{display:block;height:100%;background:var(--bar);width:0}
.how{margin:0;padding-left:22px;display:flex;flex-direction:column;gap:4px;font-size:19px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px}
.stat b{display:block;font-size:20px;line-height:1.2;font-variant-numeric:tabular-nums}
.days{display:grid;grid-template-columns:auto repeat(7,1fr);gap:6px;align-items:center}
.day{height:34px;border-radius:8px;border:1px solid var(--line);background:var(--card);padding:0;font-size:14px}
.day.done{background:var(--btn);border-color:var(--btn-line);color:var(--accent-ink)}
.day.today{box-shadow:0 0 0 3px var(--accent-soft)}
.field{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding:10px 0;border-bottom:1px solid var(--line)}
.field:last-child{border-bottom:0}.field label{flex:1 1 230px}
.watch{display:flex;flex-wrap:wrap;gap:6px;align-items:center}

button.gear{padding:8px;line-height:0;border-color:transparent;background:transparent;color:var(--soft)}
button.gear:hover{color:var(--ink)}
dialog.settings{border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);padding:18px;width:min(380px,calc(100vw - 32px))}
dialog.settings::backdrop{background:rgb(0 0 0/.45)}
dialog.settings form{display:flex;flex-direction:column;gap:16px;margin:0}
dialog.settings .group{display:flex;flex-direction:column;gap:8px}
.seg{display:flex;gap:6px}.seg button{flex:1;padding:8px 10px}
.swatches{display:flex;flex-wrap:wrap;gap:8px}
.swatch{width:34px;height:34px;padding:0;border-radius:50%;border:0;background:linear-gradient(135deg,oklch(.68 .19 var(--sh)),oklch(.48 .17 var(--sh)))}
.swatch[aria-pressed=true]{box-shadow:0 0 0 3px var(--card),0 0 0 5px var(--ink)}
@media (max-width:420px){.clock{font-size:52px}.how{font-size:17px}}
@media (prefers-reduced-motion:no-preference){.bar i{transition:width .25s linear}}
```

## The settings panel

Every interactive page has it. A small button at the right end of the header opens a panel where the user sets light or dark, the accent color and the text size. Their choice is saved on their device and wins over the page's starting `--h`.

Put the button in the `header`, after the `h1` and the chip:

```html
<button class="gear" id="openSettings" type="button" aria-label="Settings" title="Settings"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h9M19 7h1M4 17h1M11 17h9"/><circle cx="16" cy="7" r="3"/><circle cx="8" cy="17" r="3"/></svg></button>
```

Paste this script as it is, before the page's own script. It builds the panel, applies the saved look straight away and needs nothing else:

```js
const LOOK_KEY="learn-look";
const HUES=[["Red",25],["Orange",55],["Yellow",90],["Green",150],["Teal",195],["Blue",255],["Purple",300],["Pink",350]];
const SIZES=[["Normal",1],["Large",1.15],["Larger",1.3]];
const look={theme:"auto",hue:null,zoom:1};
try{Object.assign(look,JSON.parse(localStorage.getItem(LOOK_KEY))||{})}catch(e){}
function applyLook(){
  const r=document.documentElement;
  r.style.colorScheme=look.theme==="auto"?"light dark":look.theme;
  if(look.hue!=null)r.style.setProperty("--h",look.hue);
  r.style.setProperty("--zoom",look.zoom);
}
applyLook();
function buildSettings(){
  const hueNow=()=>Number(look.hue!=null?look.hue:getComputedStyle(document.documentElement).getPropertyValue("--h"));
  const d=document.createElement("dialog");d.className="settings";
  d.innerHTML=`<form method="dialog">
    <div class="row spread"><h3>Settings</h3><button class="ghost" value="close">Done</button></div>
    <div class="group"><b class="small">Appearance</b><div class="seg" data-k="theme">
      ${[["Auto","auto"],["Light","light"],["Dark","dark"]].map(([n,v])=>`<button type="button" data-v="${v}">${n}</button>`).join("")}</div></div>
    <div class="group"><b class="small">Accent color</b><div class="swatches" data-k="hue">
      ${HUES.map(([n,v])=>`<button type="button" class="swatch" style="--sh:${v}" data-v="${v}" aria-label="${n}" title="${n}"></button>`).join("")}</div></div>
    <div class="group"><b class="small">Text size</b><div class="seg" data-k="zoom">
      ${SIZES.map(([n,v])=>`<button type="button" data-v="${v}">${n}</button>`).join("")}</div></div>
    <div class="group" id="settingsExtra" hidden></div>
  </form>`;
  document.body.append(d);
  const paint=()=>d.querySelectorAll("[data-k]").forEach(g=>{
    const cur=g.dataset.k==="hue"?hueNow():look[g.dataset.k];
    g.querySelectorAll("button").forEach(b=>{
      const on=String(cur)===b.dataset.v;
      if(g.dataset.k==="hue")b.setAttribute("aria-pressed",on);else b.classList.toggle("on",on);
    });
  });
  d.addEventListener("click",e=>{
    if(e.target===d){d.close();return}
    const b=e.target.closest("[data-k] button");if(!b)return;
    const k=b.parentElement.dataset.k;
    look[k]=k==="theme"?b.dataset.v:Number(b.dataset.v);
    try{localStorage.setItem(LOOK_KEY,JSON.stringify(look))}catch(e){}
    applyLook();paint();
  });
  document.getElementById("openSettings").addEventListener("click",()=>{paint();d.showModal()});
}
buildSettings();
```

- **Settings of the page's own** go in the same panel, never in a second place. Un-hide `#settingsExtra` and add rows to it with the same `.group` / `.seg` look. Add one only when this page really has the choice: timer sound on or off, the day the week starts, a "Reset my progress" button (always behind a confirm). Save those with the page's own data, not in `learn-look`.
- The look is saved per device on purpose, so a phone and a laptop can differ. Never store it with the tracked progress.
- Because the user can change the accent and the theme, every colour must come from the variables. A hard-coded colour will not follow the settings.

## The parts

| Part | Use it for |
| --- | --- |
| `.wrap` > `header` (an `h1`, a save-state `.chip`, the settings button) > `.tabs` > `main` | The whole page: one calm column, at most four tabs |
| `.card` | One job per card: today's session, a check-in, a list |
| `button.primary.big` | The single main action on a screen ("Start") |
| `.clock` + `.bar` + `ol.how` | A running timer: big time, progress, the three steps to do now |
| `ol.steps` | A session laid out before it starts: step name on the left, time on the right |
| `.stats` / `.stat` | Three or four headline numbers: this week, streak, total |
| `.days` / `.day` | A calendar-style tracker grid, one square per day |
| `.field` | One row of a check-in or form: label, input, an optional hint |
| `.note`, `.note.good`, `.note.bad` | A tip, a win, a warning |
| `.watch` | A row of video timestamp links (the enhance step fills these in) |

## How these pages behave

- One main thing per screen. The first tab is always what to do today, with one big button.
- Short, plain sentences. Steps start with a verb. No paragraph longer than two lines.
- It works on a phone: people practise away from their desk.
- Light, dark and every accent work with no extra effort; never hard-code a colour outside the variables.

#!/usr/bin/env python3
"""Собирает статическую страницу презентации (index.html) из project/.

Проект — набор файлов project/slides/<id>.html, по одному слайду на файл,
с заметками докладчика в <aside>. Редактор claude-slides работает локально,
поэтому для GitHub Pages нужна отдельная сборка: все слайды в одной странице,
переключение на кнопки и стрелки, анимация появления по слайду.

Запуск:  python3 build-site.py
"""

import json
import pathlib
import re
from html import escape

from scenes import SCENES, SCENES_CSS

ROOT = pathlib.Path(__file__).resolve().parent
PROJ = ROOT / "project"


def load_slides():
    deck = json.loads((PROJ / "deck.json").read_text(encoding="utf-8"))
    slides = []
    for sid in deck["order"]:
        raw = (PROJ / "slides" / f"{sid}.html").read_text(encoding="utf-8")
        m = re.search(r"<aside>(.*?)</aside>", raw, re.S)
        notes = escape(m.group(1)).strip() if m else ""
        body = raw.replace(m.group(0), "") if m else raw
        body = re.sub(r'\s*data-transition="[^"]*"', "", body)
        plain = re.sub(r"<[^>]+>", " ", body)
        plain = re.sub(r"\s+", " ", plain)
        slides.append({"id": sid, "html": body.strip(), "notes": notes,
                       "text": plain})
    return deck, slides


def font_links(deck):
    return "\n".join(
        f'<link rel="stylesheet" href="{f["href"]}">'
        for f in deck.get("faces", {}).values()
    )


CSS = """
*{box-sizing:border-box}
html,body{margin:0;height:100%;background:var(--pagebg,#131c19);
  transition:background .45s ease;color:#f5f2e9;
  font-family:Inter,Arial,sans-serif;overflow:hidden}
#stage{position:fixed;inset:0;overflow:hidden}

/* ================= слайды и кадр 1920x1080 ================= */
.slide{position:absolute;inset:0;display:none;opacity:0}
.slide.active{display:block;opacity:1;
  animation:slideIn .55s cubic-bezier(.22,.7,.3,1) both}
.slide.active.back{animation-name:slideBack}
@keyframes slideIn{
  from{opacity:0;transform:translate3d(90px,0,0)}
  to{opacity:1;transform:translate3d(0,0,0)}
}
@keyframes slideBack{
  from{opacity:0;transform:translate3d(-90px,0,0)}
  to{opacity:1;transform:translate3d(0,0,0)}
}
@keyframes slideFade{
  from{opacity:0}
  to{opacity:1}
}
.canvas{position:absolute;left:50%;top:50%;width:1920px;height:1080px;
  transform:translate(-50%,-50%) scale(var(--s,1));transform-origin:center center}
.canvas>section{width:1920px;height:1080px;position:relative;overflow:hidden;
  box-sizing:border-box;isolation:isolate}

/* ================= появление элементов ================= */
/* размеры задаются в «пикселях холста» 1920x1080, поэтому на экране
   они выглядят крупно при любом размере окна */
.anim{opacity:0;will-change:opacity,transform,filter}
.slide.in .anim{
  animation:enter .8s cubic-bezier(.19,1,.22,1) both;
  animation-delay:var(--d,0ms);
}
@keyframes enter{
  from{opacity:0;transform:translate3d(0,120px,0) scale(.86) rotate(.6deg);
       filter:blur(14px)}
  55%{opacity:1}
  to{opacity:1;transform:translate3d(0,0,0) scale(1) rotate(0);filter:blur(0)}
}

/* заголовки: крупнее, с расфокусом и мягким «выдохом» */
.slide.in .anim.h1{
  animation-name:enterTitle;
  animation-duration:1s;
}
@keyframes enterTitle{
  from{opacity:0;transform:translate3d(-70px,40px,0) scale(.82);
       filter:blur(20px);letter-spacing:.12em}
  45%{opacity:1}
  to{opacity:1;transform:translate3d(0,0,0) scale(1);
     filter:blur(0);letter-spacing:normal}
}

/* «печать» заголовка слева направо — линия под ним */
.rule{position:absolute;left:0;bottom:-18px;height:8px;width:0;
  border-radius:4px;background:linear-gradient(90deg,#cbe86b,#1d6b5f);
  box-shadow:0 0 22px rgba(203,232,107,.45)}
.slide.in .rule{animation:ruleDraw .9s cubic-bezier(.19,1,.22,1) both;
  animation-delay:calc(var(--d,0ms) + 260ms)}
@keyframes ruleDraw{
  from{width:0;opacity:0}
  to{width:190px;opacity:1}
}

/* крупные номера 01 / 02 — «выстреливают» */
.slide.in .anim.num{animation-name:numPop;animation-duration:.85s}
@keyframes numPop{
  from{opacity:0;transform:scale(.2) rotate(-14deg);filter:blur(16px)}
  65%{transform:scale(1.25) rotate(3deg)}
  to{opacity:1;transform:scale(1) rotate(0);filter:blur(0)}
}

/* ================= ореолы и глубина сцены ================= */
#aura{position:fixed;inset:-20%;pointer-events:none;z-index:1;opacity:.8;
  background:
    radial-gradient(circle at 18% 22%,rgba(29,107,95,.42),transparent 42%),
    radial-gradient(circle at 82% 78%,rgba(203,232,107,.16),transparent 46%);
  filter:blur(40px);animation:auraDrift 26s ease-in-out infinite alternate}
@keyframes auraDrift{
  from{transform:translate3d(-2%,-1%,0) scale(1)}
  to{transform:translate3d(3%,2%,0) scale(1.08)}
}
#dots{position:fixed;inset:0;pointer-events:none;z-index:2;opacity:.5;
  background-image:radial-gradient(#f5f2e9 1px,transparent 1px);
  background-size:34px 34px;
  mask-image:radial-gradient(ellipse at center,transparent 38%,#000 100%);
  -webkit-mask-image:radial-gradient(ellipse at center,transparent 38%,#000 100%)}
#vignette{position:fixed;inset:0;pointer-events:none;z-index:3;
  box-shadow:inset 0 0 260px rgba(0,0,0,.6)}

/* плавающие «молекулы» — тематический фон */
.mol{position:fixed;width:var(--r,10px);height:var(--r,10px);border-radius:50%;
  background:#cbe86b;opacity:var(--o,.18);pointer-events:none;z-index:2;
  filter:blur(.4px);
  animation:float var(--t,18s) ease-in-out infinite alternate}
@keyframes float{
  from{transform:translate3d(0,0,0)}
  to{transform:translate3d(var(--dx,40px),var(--dy,-60px),0)}
}

/* ================= верхняя полоса прогресса ================= */
#progressWrap{position:fixed;left:0;right:0;top:0;height:4px;z-index:70;
  background:rgba(61,74,68,.35)}
#progress{height:100%;width:0;
  background:linear-gradient(90deg,#1d6b5f,#cbe86b);
  transition:width .55s cubic-bezier(.22,.7,.3,1);
  box-shadow:0 0 18px rgba(203,232,107,.6)}
#progressWrap::after{content:'';position:absolute;inset:0;pointer-events:none;
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent);
  background-size:220px 100%;background-repeat:no-repeat;
  animation:sheen 3.2s linear infinite}
@keyframes sheen{from{background-position:-240px 0}to{background-position:110% 0}}

/* ================= нижняя панель ================= */
#hud{position:fixed;left:0;right:0;bottom:0;height:52px;display:flex;gap:16px;
  align-items:center;justify-content:space-between;padding:0 20px;
  background:transparent;border-top:1px solid transparent;
  font-size:14px;z-index:50;color:#a9b5ae;pointer-events:none;
  opacity:.34;transition:opacity .22s ease}
#hud:hover{opacity:1;background:rgba(11,18,16,.72);
  border-top-color:rgba(36,48,43,.8);backdrop-filter:blur(8px)}
#hud>*{pointer-events:auto}
#hud button{background:#24302b;color:#f5f2e9;border:1px solid #3d4a44;
  border-radius:8px;padding:6px 14px;font:inherit;cursor:pointer;
  transition:background .2s ease,transform .15s ease,border-color .2s ease}
#hud button:hover{background:#1d6b5f;border-color:#1d6b5f;transform:translateY(-2px)}
#hud button:active{transform:translateY(0) scale(.95)}
#pos{display:inline-block;min-width:56px;text-align:center;
  transition:transform .28s cubic-bezier(.19,1,.22,1),color .28s ease}
#pos.bump{transform:scale(1.28);color:#cbe86b}

/* ================= зоны клика по половинам экрана ================= */
/* сами зоны не рисуются и не ловят мышь — клик обрабатывается на документе,
   поэтому ховер-эффекты внутри слайда продолжают работать */
.edge{position:fixed;top:0;bottom:52px;width:170px;z-index:38;
  pointer-events:none;display:flex;align-items:center;font-size:34px;
  color:#cbe86b;opacity:0;transition:opacity .28s ease;
  text-shadow:0 0 26px rgba(203,232,107,.45)}
.edge.l{left:0;justify-content:flex-start;padding-left:26px;
  background:linear-gradient(90deg,rgba(11,18,16,.55),rgba(11,18,16,0))}
.edge.r{right:0;justify-content:flex-end;padding-right:26px;
  background:linear-gradient(270deg,rgba(11,18,16,.55),rgba(11,18,16,0))}
.edge.on{opacity:.9}
@media (prefers-reduced-motion:reduce){.edge{transition:none}}

#hint{position:fixed;left:50%;bottom:74px;translate:-50% 0;z-index:55;
  background:rgba(36,48,43,.94);color:#c9d3cd;font-size:13px;
  padding:8px 16px;border-radius:999px;border:1px solid #3d4a44;
  pointer-events:none;transition:opacity .6s ease;animation:hintPulse 2.4s ease-in-out infinite}
@keyframes hintPulse{
  0%,100%{box-shadow:0 0 0 rgba(203,232,107,0)}
  50%{box-shadow:0 0 22px rgba(203,232,107,.28)}
}
#hint.gone{opacity:0;animation:none}

/* ================= заметки докладчика ================= */
#notes{position:fixed;right:20px;bottom:68px;max-width:560px;max-height:64vh;
  overflow:auto;background:#f5f2e9;color:#131c19;padding:20px 24px;
  border-radius:14px;font-size:15px;line-height:1.5;z-index:60;
  box-shadow:0 18px 48px rgba(0,0,0,.5);display:none}
#notes.show{display:block;animation:panelIn .34s cubic-bezier(.19,1,.22,1) both}
@keyframes panelIn{
  from{opacity:0;transform:translate3d(24px,16px,0) scale(.97)}
  to{opacity:1;transform:translate3d(0,0,0) scale(1)}
}
#notes h3{font-family:Unbounded,Inter,sans-serif;font-size:15px;margin:0 0 10px}
#notes p{margin:0;white-space:pre-wrap}
#notes .note{display:none}
#notes .note.active{display:block}

/* карточки внутри слайда: живой отклик на курсор (только веб) */
.canvas>section div[style*="border-radius"]{
  transition:transform .3s cubic-bezier(.19,1,.22,1),box-shadow .3s ease,
             border-color .3s ease}
.canvas>section div[style*="border-radius"]:hover{
  transform:translateY(-6px);
  box-shadow:0 18px 40px rgba(0,0,0,.28);
  border-color:#cbe86b!important;
}

@media (prefers-reduced-motion:reduce){
  .anim,.slide.in .anim{animation:none!important;opacity:1;
    transform:none!important;filter:none!important}
  .rule{width:190px;animation:none!important}
  .slide,.slide.active{animation:none;transition:none}
  #progress{transition:none}
  #aura,.mol,#hint{animation:none!important}
  .canvas>section div[style*="border-radius"]:hover{transform:none}
}
"""

CSS += SCENES_CSS

JS = """
(function(){
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var stage  = document.getElementById('stage');
  var pos    = document.getElementById('pos');
  var bar    = document.getElementById('progress');
  var hint   = document.getElementById('hint');
  var notes  = document.getElementById('notes');
  var cur = 0, started = false;

  function scale(){
    var s = Math.min(stage.clientWidth / 1920, stage.clientHeight / 1080);
    document.querySelectorAll('.canvas').forEach(function(c){
      c.style.setProperty('--s', s);
    });
  }

  /* --- подготовка: классы, задержки каскада, подчёркивания, номера --- */
  function prep(){
    slides.forEach(function(sl){
      var sec = sl.querySelector('section');
      if(!sec) return;
      var isCover = (sl.dataset.i === '0' || sec.id === 'cover');
      var top = Array.prototype.slice.call(sec.children);
      var i = 0;

      top.forEach(function(el){
        if(el.tagName === 'BR') return;
        el.classList.add('anim');
        var isHead = /^H[12]$/.test(el.tagName);
        if(isHead) el.classList.add('h1');
        el.style.setProperty('--d', Math.min(i * 110, 660) + 'ms');

        /* линия под заголовком (кроме титульного слайда) */
        if(isHead && !isCover){
          el.style.position = 'relative';
          var r = document.createElement('i');
          r.className = 'rule';
          r.style.setProperty('--d', el.style.getPropertyValue('--d'));
          el.appendChild(r);
        }
        i++;
      });

      /* вторая волна: содержимое карточек и списков */
      top.forEach(function(el){
        var base = parseFloat(el.style.getPropertyValue('--d')) || 0;
        if(!el.children.length) return;
        var kids = Array.prototype.slice.call(el.children);
        var j = 0;
        kids.forEach(function(k){
          if(k.tagName === 'BR' || k.classList.contains('rule')) return;
          k.classList.add('anim');
          k.style.setProperty('--d', Math.min(base + 130 + j * 85, 1400) + 'ms');
          j++;
        });
      });

      /* крупные двузначные номера 01, 02, 03 */
      sec.querySelectorAll('span,div,h3').forEach(function(el){
        var t = (el.textContent || '').trim();
        if(/^\\d{2}$/.test(t) && el.children.length === 0){
          el.classList.add('num');
        }
      });
    });

    /* плавающие молекулы */
    var host = document.body;
    for(var n = 0; n < 14; n++){
      var d = document.createElement('div');
      d.className = 'mol';
      d.style.left = (Math.random() * 100) + '%';
      d.style.top  = (Math.random() * 100) + '%';
      d.style.setProperty('--r', (10 + Math.random() * 26).toFixed(0) + 'px');
      d.style.setProperty('--o', (0.14 + Math.random() * 0.24).toFixed(2));
      d.style.setProperty('--t', (14 + Math.random() * 16).toFixed(1) + 's');
      d.style.setProperty('--dx', ((Math.random() - .5) * 160).toFixed(0) + 'px');
      d.style.setProperty('--dy', ((Math.random() - .5) * 160).toFixed(0) + 'px');
      d.style.animationDelay = (-Math.random() * 20).toFixed(1) + 's';
      host.appendChild(d);
    }
  }

  /* катсцена: слайд получает свой cue-класс ещё на сборке (см. build()) */
  function cue(slideSec){
    var bg = slideSec.querySelector('.bg');
    if(!bg) return;
    var on = (slideSec.getAttribute('data-cue') || '').split(/\\s+/)
      .filter(Boolean).map(function(c){ return 'cue-' + c; });
    bg.classList.forEach(function(c){
      if(c.indexOf('cue-') === 0 && on.indexOf(c) < 0) bg.classList.remove(c);
    });
    on.forEach(function(c){ bg.classList.add(c); });
  }

  var lastDir = 1;
  function show(n, dir){
    var first = !started; started = true;
    if(dir) lastDir = dir;
    if(first) setTimeout(function(){ hint.classList.add('gone'); }, 6000);
    cur = (n + slides.length) % slides.length;

    slides.forEach(function(s, i){
      s.classList.toggle('active', i === cur);
      s.classList.remove('in');
    });
    void slides[cur].offsetWidth;          /* перезапуск анимации */
    slides[cur].classList.add('in');
    slides[cur].classList.toggle('back', lastDir < 0);
    cue(slides[cur]);

    /* поля вокруг канвы красятся в цвет слайда — без чёрной окантовки */
    var sb = getComputedStyle(slides[cur].querySelector('section')).backgroundColor;
    if(sb && sb !== 'rgba(0, 0, 0, 0)'){
      document.documentElement.style.setProperty('--pagebg', sb);
    }

    pos.textContent = (cur + 1) + ' / ' + slides.length;
    pos.classList.remove('bump');
    void pos.offsetWidth;
    pos.classList.add('bump');
    clearTimeout(pos._t);
    pos._t = setTimeout(function(){ pos.classList.remove('bump'); }, 280);
    bar.style.width = ((cur + 1) / slides.length * 100) + '%';

    document.querySelectorAll('#notes .note').forEach(function(d, i){
      d.classList.toggle('active', i === cur);
    });
    if(location.hash !== '#' + (cur + 1)){
      history.replaceState(null, '', '#' + (cur + 1));
    }
  }

  function toggle(){
    notes.classList.toggle('show');
    if(notes.classList.contains('show')) notes.scrollTop = 0;
  }

  function step(d){ hint.classList.add('gone'); show(cur + d, d); }

  document.getElementById('next').onclick = function(){ step(1); };
  document.getElementById('prev').onclick = function(){ step(-1); };
  document.getElementById('toggleNotes').onclick = toggle;
  window.addEventListener('resize', scale);

  window.addEventListener('keydown', function(e){
    var k = e.key, lk = k.toLowerCase();
    if(['ArrowRight','ArrowDown',' ','PageDown','Enter'].indexOf(k) >= 0){
      e.preventDefault(); step(1);
    } else if(['ArrowLeft','ArrowUp','PageUp'].indexOf(k) >= 0){
      e.preventDefault(); step(-1);
    } else if(k === 'Home'){ show(0); }
    else if(k === 'End'){ show(slides.length - 1); }
    else if(lk === 'n'){ toggle(); }
    else if(lk === 'f'){
      document.fullscreenElement ? document.exitFullscreen()
                                 : document.documentElement.requestFullscreen();
    }
  });

  /* --- клик по половинам экрана: справа вперёд, слева назад --- */
  var touchAt = 0, selAt = 0;
  var edgeL = document.getElementById('edgeL');
  var edgeR = document.getElementById('edgeR');
  function nearEdges(x, y){
    var W = window.innerWidth, H = window.innerHeight;
    var inStage = y < H - 52;              /* панель снизу не считается */
    edgeL.classList.toggle('on', inStage && x < 170);
    edgeR.classList.toggle('on', inStage && x > W - 170);
  }

  document.addEventListener('mousemove', function(e){
    nearEdges(e.clientX, e.clientY);
  }, {passive:true});

  document.addEventListener('click', function(e){
    if(e.button !== 0 || e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return;
    if(Date.now() - touchAt < 700) return;      /* после свайпа клик не нужен */
    if(Date.now() - selAt < 260) return;       /* только что выделяли текст */
    if(e.clientY > window.innerHeight - 52) return;   /* нижняя панель — не листаем */
    if(e.target && e.target.closest &&
       e.target.closest('#hud,#notes,a,button,input,select,textarea,label')) return;
    var sel = window.getSelection();
    if(sel && String(sel).trim().length > 2) return;
    step(e.clientX < window.innerWidth / 2 ? -1 : 1);
  });

  /* выделение текста мышью не должно листать */
  document.addEventListener('mouseup', function(){
    var sel = window.getSelection();
    if(sel && String(sel).trim().length > 2) selAt = Date.now();
  }, {passive:true});

  /* уход мыши за окно — убираем стрелки */
  window.addEventListener('blur', function(){
    edgeL.classList.remove('on'); edgeR.classList.remove('on');
  });

  /* свайп на телефоне */
  var x0 = null, y0 = null;
  stage.addEventListener('touchstart', function(e){
    x0 = e.touches[0].clientX; y0 = e.touches[0].clientY;
  }, {passive:true});
  stage.addEventListener('touchend', function(e){
    if(x0 === null) return;
    var dx = e.changedTouches[0].clientX - x0;
    var dy = e.changedTouches[0].clientY - y0;
    if(Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy)) step(dx < 0 ? 1 : -1);
    touchAt = Date.now();
    x0 = y0 = null;
  }, {passive:true});

  prep();
  scale();
  show((parseInt(location.hash.slice(1), 10) || 1) - 1);
})();
"""


# словари наведения катсцен: первый ответивший на слайде — главный эффект
CUE_RULES = [
    ("smog",  r"выброс|дым|пыл|смог|загрязн|атмосфер|отход|свалк|авари"),
    ("react", r"реакц|синтез|соединени|разложени|обжиг|катализ|уравнени"),
    ("drop",  r"кислот|абсорбц|раствор|жидкост|электролит|"
              r"\bвод[аыеу]|водород|водн"),
    ("flow",  r"сырь|поток|труб|подач|транспорт|конвейер|этап"),
    ("atom",  r"атом|молекул|элемент|формул|веществ"),
]


# какой куй умеют показать объекты, реально стоящие в фоне слайда
CUE_OBJECTS = [
    ("react", r"rdot|rflash|\brx\b|mflash|\bconv\b|gear|hex|mg"),
    ("smog",  r"puff|smoke|filt|chimney"),
    ("drop",  r"droplet|stagebar|mdot|nuc"),
    ("flow",  r"\brp\b|\bcap\b|\bgate\b|\bpipe\b|dash|\bnod\b|icon|mtn"),
    ("atom",  r"nuc|orbit|spark|hex|mdot|conv"),
]


def choose_cues(slide):
    """Главный куй слайда: по смыслу текста, но только среди тех эффектов,
    которые этот слайд действительно может показать (иначе — no-op)."""
    text = slide["text"].lower()
    # сцена живёт отдельно от текста слайда — сканируем обе разметки
    markup = slide["html"] + SCENES.get(slide["id"], "")
    available = {name for name, pat in CUE_OBJECTS if re.search(pat, markup)}
    scored = []
    for name, pattern in CUE_RULES:
        if name not in available:
            continue
        n = len(re.findall(pattern, text))
        if n:
            scored.append((n, name))
    if not scored:
        return sorted(available)[0] if available else ""
    scored.sort(reverse=True)
    return scored[0][1]



def _with_scene(slide):
    """Вставляет сцену ПЕРВЫМ ребёнком <section>.

    Раньше .bg лежал рядом с секцией, но у секции непрозрачный
    background-color — он полностью перекрывал сцену. Внутри секции
    с z-index:-1 сцена рисуется выше её фона и ниже текста.
    """
    html = slide["html"]
    scene = SCENES.get(slide["id"], "")
    if not scene:
        return html
    cut = html.find(">", html.find("<section"))
    if cut < 0:
        return scene + html
    return html[:cut + 1] + scene + html[cut + 1:]


def build():
    deck, slides = load_slides()
    notes_html = "\n".join(
        f'<div class="note" data-for="{i}"><p>{s["notes"]}</p></div>'
        for i, s in enumerate(slides)
    )
    body = "".join(
        f'<div class="slide" data-i="{i}" data-cue="{escape(choose_cues(s))}">'
        f'<div class="canvas">{_with_scene(s)}</div></div>'
        for i, s in enumerate(slides)
    )
    page = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#131c19">
<title>{escape(deck["title"])} — школьный проект · v4</title>
{font_links(deck)}
<style>{CSS}</style>
</head>
<body>
<div id="stage">
{body}
</div>
<div id="aura"></div>
<div id="dots"></div>
<div id="vignette"></div>
<div class="edge l" id="edgeL" aria-hidden="true">‹</div>
<div class="edge r" id="edgeR" aria-hidden="true">›</div>
<div id="progressWrap"><div id="progress"></div></div>
<div id="hint">Клик слева / справа — листать · ← → · N — заметки · F — экран</div>
<div id="hud">
  <div><b style="color:#f5f2e9">{escape(deck["title"])}</b>
       <span style="color:#5c665f">·</span> <span id="pos">1 / {len(slides)}</span></div>
  <div style="display:flex;gap:8px">
    <button id="prev" aria-label="Назад">←</button>
    <button id="next" aria-label="Вперёд">→</button>
    <button id="toggleNotes">Заметки (N)</button>
  </div>
</div>
<div id="notes">
  <h3>Заметки докладчика</h3>
{notes_html}
</div>
<noscript>
<style>.slide{{display:block;position:relative;opacity:1;height:auto}}
.canvas{{position:relative;left:0;top:0;transform:none}}
.anim{{opacity:1}}.rule{{width:190px}}</style>
</noscript>
<script>{JS}</script>
</body>
</html>
"""
    out = ROOT / "index.html"
    out.write_text(page, encoding="utf-8")
    print(f"index.html: {len(slides)} слайдов, {len(page)} байт")


if __name__ == "__main__":
    build()

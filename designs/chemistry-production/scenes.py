#!/usr/bin/env python3
"""Фоновые сцены для каждого слайда: SVG/CSS-объекты с анимацией.

Каждая сцена — это <div class="bg">…</div>, который вставляется первым
ребёнком внутрь <section> слайда. Он лежит на z-index:-1, поэтому
не перекрывает текст, но и не пропадает под фоном секции
(для этого у секции стоит isolation:isolate).

SCENES_CSS дописывается в общий <style>, SCENES — словарь id → разметка.
"""

SPARK = ('<i class="spark" style="left:{l}%;--dx:{dx}px;--o:{o};'
         '--t:{t}s;animation-delay:{d}s"></i>')

SCENES_CSS = """
/* ================= фоновые сцены слайдов ================= */
.bg{position:absolute;inset:0;z-index:-1;overflow:hidden;pointer-events:none}

/* крупные световые пятна: дают движение по всему слайду */
.bg::before{content:'';position:absolute;inset:-25%;pointer-events:none;
  background:
    radial-gradient(closest-side at 22% 30%,rgba(63,192,170,.46),transparent 72%),
    radial-gradient(closest-side at 78% 26%,rgba(203,232,107,.38),transparent 70%),
    radial-gradient(closest-side at 62% 82%,rgba(29,107,95,.52),transparent 74%),
    radial-gradient(closest-side at 14% 78%,rgba(176,125,42,.28),transparent 70%);
  filter:blur(28px);animation:drift 9s ease-in-out infinite alternate}

/* второй слой — контрдвижение, чтобы фон «дышал» */
.bg::after{content:'';position:absolute;inset:-30%;pointer-events:none;
  background:
    radial-gradient(closest-side at 70% 20%,rgba(203,232,107,.32),transparent 68%),
    radial-gradient(closest-side at 30% 85%,rgba(63,192,170,.34),transparent 72%);
  filter:blur(46px);animation:drift2 13s ease-in-out infinite alternate}

@keyframes drift{0%{transform:translate3d(-5%,-4%,0) scale(1)}
  100%{transform:translate3d(6%,5%,0) scale(1.18)}}
@keyframes drift2{0%{transform:translate3d(5%,4%,0) scale(1.16)}
  100%{transform:translate3d(-6%,-5%,0) scale(1)}}

/* ===== ОДНОРАЗОВАЯ КАТСЦЕНА при входе на слайд ===== */
.cine{position:absolute;inset:0;pointer-events:none;opacity:0}
.cine i{position:absolute;left:50%;top:50%;width:var(--sz,160px);height:var(--sz,160px);
  margin:calc(var(--sz,160px) / -2) 0 0 calc(var(--sz,160px) / -2);
  border-radius:50%;background:var(--c,#cbe86b);opacity:0;
  box-shadow:0 0 60px 22px rgba(203,232,107,.45)}

/* запуск: класс .in вешается на секцию при каждом показе слайда */
.slide.in .cine{animation:cineShow 2400ms ease-out both}
.slide.in .cine i{animation:cineFly 2400ms cubic-bezier(.16,.84,.24,1) both;
  animation-delay:var(--cd,0ms)}

@keyframes cineShow{0%{opacity:1}92%{opacity:1}100%{opacity:0}}
@keyframes cineFly{
  0%{opacity:0;transform:translate3d(0,0,0) scale(.15)}
  14%{opacity:1;transform:translate3d(0,0,0) scale(1)}
  70%{opacity:.9;transform:translate3d(var(--tx,0),var(--ty,0),0) scale(1.35)}
  100%{opacity:0;transform:translate3d(var(--tx,0),var(--ty,0),0) scale(.35)}}

/* центральная вспышка-кольцо в момент входа */
.cine::after{content:'';position:absolute;left:50%;top:50%;width:220px;height:220px;
  margin:-110px 0 0 -110px;border-radius:50%;border:8px solid rgba(203,232,107,.85);
  opacity:0}
.slide.in .cine::after{animation:cineRing 2000ms ease-out 120ms both}
@keyframes cineRing{0%{opacity:0;transform:scale(.2)}
  16%{opacity:1}100%{opacity:0;transform:scale(9)}}

@media (prefers-reduced-motion:reduce){
  .slide.in .cine,.slide.in .cine i,.slide.in .cine::after{animation:none!important}
}

/* вход сцены: заметный «толчок» при появлении слайда */
.slide.active .bg>.nuc,.slide.active .bg>.atom,.slide.active .bg>.mg,
.slide.active .bg>.rx,.slide.active .bg>.pipe,.slide.active .bg>.mtn{
  animation:sceneIn 1100ms cubic-bezier(.2,.8,.2,1) both}
@keyframes sceneIn{0%{opacity:0;transform:scale(.82)}
  60%{opacity:1;transform:scale(1.04)}100%{transform:scale(1)}}

@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pulse{0%,100%{transform:scale(1);opacity:.5}50%{transform:scale(1.24);opacity:1}}
@keyframes rise{0%{transform:translate3d(0,40px,0);opacity:0}
  10%{opacity:var(--o,.8)}
  100%{transform:translate3d(var(--dx,0),-700px,0);opacity:0}}
@keyframes floaty{0%,100%{transform:translateY(0) rotate(0)}
  50%{transform:translateY(-30px) rotate(8deg)}}
@keyframes blink{0%,100%{opacity:.4}50%{opacity:1}}
@keyframes pipe{0%{left:-80px;opacity:0}7%{opacity:1}93%{opacity:1}
  100%{left:104%;opacity:0}}
@keyframes dashmove{to{stroke-dashoffset:-400}}
@keyframes toCenter{0%{transform:translate3d(0,0,0);opacity:0}
  12%{opacity:1}
  62%{transform:translate3d(var(--mx,0),var(--my,0),0);opacity:1}
  74%{transform:translate3d(var(--mx,0),var(--my,0),0) scale(.4);opacity:0}
  100%{opacity:0}}
@keyframes flashRing{0%,58%{transform:scale(.2);opacity:0}
  64%{opacity:.9}80%{transform:scale(3.2);opacity:0}100%{opacity:0}}
@keyframes prodOut{0%,66%{opacity:0;transform:translate3d(0,0,0)}
  74%{opacity:1}
  94%{opacity:1;transform:translate3d(var(--px,0),var(--py,0),0)}
  100%{opacity:0;transform:translate3d(var(--px,0),var(--py,0),0)}}
@keyframes smoke{0%{transform:translate(0,0) scale(.45);opacity:0}
  12%{opacity:.85}100%{transform:translate(var(--dx,70px),-540px) scale(2.9);opacity:0}}
@keyframes puffUp{0%{transform:translate(0,0) scale(.5);opacity:0;background:#b9c3bc}
  10%{opacity:.9}46%{background:#b9c3bc}
  58%{background:#cbe86b}
  100%{transform:translate(var(--dx,120px),-580px) scale(2.7);opacity:0;
       background:#cbe86b}}
@keyframes convIn{0%{transform:translate3d(var(--sx,0),var(--sy,0),0);opacity:0}
  18%{opacity:.85}66%{transform:translate3d(0,0,0);opacity:1}
  100%{transform:translate3d(0,0,0) scale(.2);opacity:0}}
@keyframes glowPulse{0%,100%{opacity:.45;box-shadow:0 0 24px rgba(203,232,107,.3)}
  50%{opacity:1;box-shadow:0 0 70px rgba(203,232,107,.9)}}
@keyframes rIn{0%{transform:translate3d(var(--fx,0),0,0);opacity:0}
  12%{opacity:1}
  46%{transform:translate3d(0,0,0);opacity:1}
  56%{transform:translate3d(0,0,0) scale(.35);opacity:0}
  100%{opacity:0}}
@keyframes dropTravel{0%{left:-70px;opacity:0;background:#e2cf52;border-color:#e2cf52}
  10%{opacity:1}
  42%{background:#b9c4be;border-color:#b9c4be}
  72%{background:#f5f2e9;border-color:#cbe86b}
  100%{left:104%;opacity:0;background:#cbe86b;border-color:#cbe86b}}

/* --- атом (титул) --- */
.atom{position:absolute}
.orbit{position:absolute;inset:0;border-radius:50%;
  border:4px solid rgba(203,232,107,.42);rotate:var(--a,0deg);
  animation:spin var(--t,26s) linear infinite}
.orbit::after{content:'';position:absolute;left:50%;top:-22px;width:44px;height:44px;
  margin-left:-22px;border-radius:50%;background:#cbe86b;
  box-shadow:0 0 60px 22px rgba(203,232,107,.65)}
.nuc{position:absolute;left:50%;top:50%;width:280px;height:280px;
  translate:-50% -50%;border-radius:50%;
  background:radial-gradient(circle at 38% 34%,#cbe86b,#1d6b5f 62%,#0b1210 100%);
  box-shadow:0 0 220px 70px rgba(29,107,95,.55);
  animation:pulse 5s ease-in-out infinite}
.spark{position:absolute;bottom:-20px;width:14px;height:14px;border-radius:50%;
  background:#cbe86b;animation:rise var(--t,15s) linear infinite}

/* --- сетка связей (план) --- */
.netsvg{position:absolute;inset:0;width:100%;height:100%}
.dash{stroke-dasharray:16 22;animation:dashmove 9s linear infinite}
.nod{animation:blink 4.5s ease-in-out infinite}

/* --- слияние веществ (что это такое) --- */
.mg{position:absolute;left:50%;top:62%;translate:-50% -50%;width:1000px;height:420px}
.mdot{position:absolute;border-radius:50%;background:#cbe86b;
  box-shadow:0 0 34px 10px rgba(203,232,107,.28);
  animation:toCenter 9s cubic-bezier(.4,0,.2,1) infinite}
.mflash{position:absolute;left:50%;top:50%;width:300px;height:300px;
  margin:-150px 0 0 -150px;border-radius:50%;border:5px solid #cbe86b;
  animation:flashRing 9s ease-out infinite}

/* --- восходящие потоки сырья --- */
.rp{position:absolute;bottom:-30px;width:34px;height:34px;border-radius:50%;
  animation:rise var(--t,13s) linear infinite}

/* --- конвейер этапов --- */
.pipe{position:absolute;left:6%;right:6%;top:82%;height:12px;border-radius:6px;
  background:linear-gradient(90deg,rgba(203,232,107,.12),rgba(203,232,107,.85),
             rgba(203,232,107,.12))}
.gate{position:absolute;top:calc(82% - 90px);width:12px;height:190px;border-radius:6px;
  background:#cbe86b;opacity:.55;animation:glowPulse 4s ease-in-out infinite}
.cap{position:absolute;top:calc(82% - 18px);width:40px;height:40px;border-radius:10px;
  background:#1d6b5f;border:2px solid #cbe86b;
  animation:pipe var(--t,11s) linear infinite}

/* --- шестерни и цикл (принципы) --- */
.gear{position:absolute;border-radius:50%;border:20px dashed rgba(63,192,170,.5);
  animation:spin var(--t,24s) linear infinite}
.gear.rev{animation-direction:reverse;border-color:rgba(203,232,107,.5)}

/* --- кристаллическая решётка (отрасли) --- */
.hex{position:absolute;width:210px;height:184px;
  background:rgba(203,232,107,.30);
  clip-path:polygon(50% 0,100% 25%,100% 75%,50% 100%,0 75%,0 25%);
  animation:floaty var(--t,9s) ease-in-out infinite}

/* --- катсцена реакции --- */
.rx{position:absolute;left:50%;top:74%;translate:-50% -50%;width:1200px;height:320px}
.rdot{position:absolute;left:50%;top:50%;width:58px;height:58px;margin:-29px 0 0 -29px;
  border-radius:50%;background:#cbe86b;
  box-shadow:0 0 46px 18px rgba(203,232,107,.55)}
.rflash{position:absolute;left:50%;top:50%;width:320px;height:320px;
  margin:-160px 0 0 -160px;border-radius:50%;border:6px solid #cbe86b;
  animation:flashRing 10s ease-out infinite}

/* --- катсцена серной кислоты --- */
.droplet{position:absolute;width:40px;height:40px;border-radius:50%;
  border:4px solid #cbe86b;animation:dropTravel var(--t,9s) linear infinite}
.stagebar{position:absolute;top:calc(88% - 110px);width:10px;height:190px;
  border-radius:5px;background:#3fc0aa;opacity:.65;
  animation:blink 5s ease-in-out infinite}

/* --- горы и заводы (Кыргызстан) --- */
.mtn{position:absolute;left:0;right:0;bottom:0;width:100%;height:52%;opacity:.5;
  -webkit-mask-image:linear-gradient(180deg,transparent 0,rgba(0,0,0,.35) 30%,rgba(0,0,0,.75) 100%);
  mask-image:linear-gradient(180deg,transparent 0,rgba(0,0,0,.35) 30%,rgba(0,0,0,.75) 100%)}
.chimney{position:absolute;bottom:0;width:52px;height:var(--h,240px);
  background:linear-gradient(180deg,rgba(120,150,140,.55),rgba(70,95,88,.35));
  border-radius:4px 4px 0 0;opacity:.55;
  transform-origin:bottom center;
  animation:sway var(--t,7s) ease-in-out infinite alternate}
@keyframes sway{from{transform:rotate(-.8deg)}to{transform:rotate(.8deg)}}

/* ===== катсцены по ключевым словам слайда ===== */
@keyframes smogBurst{0%{opacity:0;transform:translate(0,0) scale(.5)}
  18%{opacity:1}70%{opacity:.7}
  100%{opacity:0;transform:translate(var(--dx,120px),-620px) scale(2.8)}}
@keyframes reactBurst{0%{transform:translate3d(var(--sx,0),var(--sy,0),0) scale(1);opacity:0}
  20%{opacity:1}55%{transform:translate3d(0,0,0) scale(.7);opacity:1}
  70%{transform:translate3d(0,0,0) scale(2.2);opacity:0}100%{opacity:0}}
@keyframes dropBurst{0%{left:-70px;opacity:0}15%{opacity:1}
  85%{opacity:1}100%{left:104%;opacity:0}}
@keyframes flowBurst{0%{transform:translate3d(0,40px,0) scale(.5);opacity:0}
  25%{opacity:1}100%{transform:translate3d(var(--dx,0),-620px,0) scale(1.6);opacity:0}}
@keyframes atomBurst{0%{filter:brightness(1)}35%{filter:brightness(2.1)}
  100%{filter:brightness(1)}}

.bg.cue-smog .puff,.bg.cue-smog .smoke,
.bg.cue-smog .filt,.bg.cue-smog .chimney{animation:smogBurst 2.8s ease-out infinite}
/* своя катсцена 11-го слайда: город дымит, смог ползёт */
.bg.cue-smog .smog{animation:smogRoll 14s linear infinite}
.bg.cue-smog .plume{animation:plumeRise var(--t,9.5s) ease-out infinite}
.bg.cue-smog .ctower{animation:sway var(--t,7s) ease-in-out infinite alternate}
.bg.cue-smog .bld::after{animation:winBlink var(--b,7s) steps(1,end) infinite}

.bg.cue-react .rdot,.bg.cue-react .mflash,
.bg.cue-react .rflash,.bg.cue-react .rx{animation:reactBurst 2.4s ease-in-out infinite}
.bg.cue-react .gear,.bg.cue-react .hex,
.bg.cue-react .conv,.bg.cue-react .mg{animation:reactBurst 3.1s ease-in-out infinite}

.bg.cue-drop .droplet,.bg.cue-drop .stagebar,
.bg.cue-drop .mdot,.bg.cue-drop .nuc{animation:dropBurst 2.6s linear infinite}

.bg.cue-flow .rp,.bg.cue-flow .cap,.bg.cue-flow .gate,
.bg.cue-flow .pipe,.bg.cue-flow .dash,
.bg.cue-flow .nod{animation:flowBurst 2.6s linear infinite}
.bg.cue-flow .icon,.bg.cue-flow .mtn{animation:flowBurst 3.4s linear infinite}

.bg.cue-atom .nuc{animation:atomBurst 2.6s ease-in-out infinite}
.bg.cue-atom .orbit,.bg.cue-atom .hex,
.bg.cue-atom .mdot,.bg.cue-atom .conv{animation:atomBurst 3.2s ease-in-out infinite}
.bg.cue-atom .spark{animation:rise 5.5s linear infinite}
.bg.cue-atom .rdot,.bg.cue-atom .rp{animation:atomBurst 2.4s ease-in-out infinite}
.smoke{position:absolute;width:76px;height:76px;border-radius:50%;
  background:rgba(190,200,193,.62);animation:smoke var(--t,9s) ease-out infinite}

/* --- экология: грязный → фильтр → чистый --- */
.puff{position:absolute;width:70px;height:70px;border-radius:50%;
  animation:puffUp var(--t,11s) linear infinite}
.filt{position:absolute;top:14%;bottom:8%;width:12px;border-radius:6px;
  background:repeating-linear-gradient(180deg,#cbe86b 0 18px,transparent 18px 36px);
  animation:glowPulse 3.6s ease-in-out infinite}

/* --- экология: город слева снизу и стелющийся смог --- */
/* полоса земли: строго ниже текста, чтобы силуэты не лезли под абзацы */
.ground{position:absolute;left:0;right:0;bottom:0;height:26%;overflow:hidden;
  -webkit-mask-image:linear-gradient(180deg,transparent 0,rgba(0,0,0,.55) 18%,#000 46%);
  mask-image:linear-gradient(180deg,transparent 0,rgba(0,0,0,.55) 18%,#000 46%)}

.city{position:absolute;left:0;bottom:56px;width:min(56%,1060px);height:calc(100% - 56px);
  opacity:0;animation:cityIn 1100ms cubic-bezier(.2,.8,.2,1) 180ms both}
@keyframes cityIn{from{opacity:0;transform:translateY(70px)}
  to{opacity:.95;transform:none}}

.bld{position:absolute;bottom:0;width:var(--w,90px);height:var(--h,140px);
  background:linear-gradient(180deg,rgba(66,86,78,.94),rgba(24,36,32,.98));
  border-top:1px solid rgba(150,180,166,.35);
  border-radius:3px 3px 0 0}
/* окна: редкие тёплые точки, мигают */
.bld::after{content:'';position:absolute;inset:9px 7px auto;height:calc(100% - 20px);
  background-image:radial-gradient(rgba(210,238,122,.95) 1.6px,transparent 1.8px);
  background-size:15px 20px;opacity:.62;
  animation:winBlink var(--b,6s) steps(1,end) infinite;
  animation-delay:var(--bd,0s)}
@keyframes winBlink{0%,42%{opacity:.55}50%,92%{opacity:.12}100%{opacity:.55}}

/* труба на крыше */
.ctower{position:absolute;bottom:var(--bh,120px);width:17px;height:var(--th,70px);
  background:linear-gradient(180deg,rgba(150,178,166,.6),rgba(64,88,79,.4));
  border-radius:3px 3px 0 0;transform-origin:bottom center;
  animation:sway var(--t,7s) ease-in-out infinite alternate}

/* столб дыма из трубы: поднимается и растворяется внутри полосы */
.plume{position:absolute;width:64px;height:64px;border-radius:50%;
  background:rgba(206,214,205,.82);filter:blur(2.5px);opacity:0;
  animation:plumeRise var(--t,9s) ease-out infinite;
  animation-delay:var(--pd,0s)}
@keyframes plumeRise{
  0%{opacity:0;transform:translate(0,0) scale(.42)}
  14%{opacity:.9}
  60%{opacity:.5;transform:translate(var(--dx,50px),-108px) scale(1.7)}
  100%{opacity:0;transform:translate(calc(var(--dx,50px) * 1.8),-178px) scale(2.4)}}

/* смог: мягкие пятна ползут вправо вдоль земли */
.smog{position:absolute;left:-16%;bottom:var(--sm,40px);width:var(--sw,520px);
  height:var(--sh,170px);border-radius:50%;pointer-events:none;
  background:radial-gradient(closest-side,rgba(186,196,184,.72),rgba(126,140,128,.3) 64%,transparent 82%);
  filter:blur(15px);opacity:0;
  animation:smogRoll var(--t,16s) linear infinite;
  animation-delay:var(--sd,0s)}
@keyframes smogRoll{
  0%{opacity:0;transform:translate3d(0,0,0) scale(.65)}
  14%{opacity:.95}
  70%{opacity:.72;transform:translate3d(48vw,-4%,0) scale(1.2)}
  100%{opacity:0;transform:translate3d(96vw,-8%,0) scale(1.45)}}

/* --- профессии --- */
.icon{position:absolute;animation:floaty var(--t,8s) ease-in-out infinite}

/* --- финал --- */
.conv{position:absolute;width:24px;height:24px;border-radius:50%;background:#cbe86b;
  animation:convIn var(--t,7s) ease-in-out infinite}

@media (prefers-reduced-motion:reduce){
  .bg *{animation:none!important;opacity:.25!important}
  .bg .city{opacity:.6!important;animation:none!important;transform:none!important}
  .bg .plume{display:none!important}
  .bg .smog{opacity:.35!important;animation:none!important}
}
"""

# --- помощники, чтобы не расписывать одно и то же руками ---

def _dots(points, keys=("left", "top")):
    return "".join(
        f'<circle class="nod" cx="{p[0]}" cy="{p[1]}" r="{p[2]}"/>'
        for p in points
    )


def _scene_cover():
    sparks = "".join(
        SPARK.format(l=l, dx=dx, o=o, t=t, d=d)
        for l, dx, o, t, d in [
            (9, 40, .45, 15, 0), (24, -30, .28, 18, 3), (41, 60, .34, 13, 6),
            (58, -50, .38, 17, 2), (74, 30, .28, 20, 8), (88, -20, .32, 16, 11),
        ]
    )
    return f"""<div class="bg">{_cine('atom')}
  <div class="atom" style="right:-120px;top:120px;width:780px;height:780px;opacity:.9">
    <i class="orbit" style="--a:0deg;--t:30s"></i>
    <i class="orbit" style="--a:62deg;--t:40s"></i>
    <i class="orbit" style="--a:124deg;--t:52s"></i>
    <span class="nuc"></span>
  </div>
  {sparks}
</div>"""


def _scene_plan():
    return f"""<div class="bg">{_cine('flow')}
  <svg class="netsvg" viewBox="0 0 1920 1080" preserveAspectRatio="none">
    <g fill="none" stroke="#2fa08e" stroke-width="4" opacity=".42">
      <path class="dash" d="M60 900 L380 640 L720 760 L1040 470 L1380 640 L1860 420"/>
      <path class="dash" style="animation-duration:13s" d="M120 260 L460 150 L820 290 L1160 120 L1520 250 L1880 130"/>
      <path class="dash" style="animation-duration:16s;animation-direction:reverse" d="M300 1080 L560 820 L900 900 L1240 780"/>
    </g>
    <g fill="#cbe86b" opacity=".5">
      {_dots([(380,640,11),(720,760,9),(1040,470,12),(1380,640,9),(460,150,10),
              (820,290,11),(1160,120,9),(1520,250,10),(560,820,8),(1240,780,9)])}
    </g>
  </svg>
</div>"""


def _scene_what():
    dots = [
        ("left:40px;top:120px", "390px", "90px"),
        ("left:40px;top:270px", "390px", "-60px"),
        ("left:820px;top:120px", "-390px", "90px"),
        ("left:820px;top:270px", "-390px", "-60px"),
    ]
    body = "".join(
        f'<span class="mdot" style="position:absolute;{pos};width:110px;height:110px;'
        f'--mx:{mx};--my:{my};animation-delay:{i*.35}s"></span>'
        for i, (pos, mx, my) in enumerate(dots)
    )
    return f"""<div class="bg">{_cine('react')}
  <div class="mg">{body}<span class="mflash"></span></div>
</div>"""


def _scene_raw():
    cols = [
        ("15%", "#1d6b5f", 12, 0),
        ("47%", "#b07d2a", 13, 1.4),
        ("79%", "#3f7fae", 14, 2.8),
    ]
    out = []
    for left, col, dur, off in cols:
        for k in range(5):
            out.append(
                f'<span class="rp" style="left:{left};background:{col};'
                f'--dx:{(k%3-1)*26}px;--o:.35;--t:{dur + k*0.9:.1f}s;'
                f'animation-delay:{off + k*2.1:.1f}s"></span>'
            )
    return '<div class="bg">' + _cine('flow') + "".join(out) + "</div>"


def _scene_stages():
    gates = "".join(
        f'<span class="gate" style="left:{p}%;animation-delay:{i*.5}s"></span>'
        for i, p in enumerate((22, 42, 62, 82))
    )
    caps = "".join(
        f'<span class="cap" style="--t:11s;animation-delay:{i*2.1:.1f}s"></span>'
        for i in range(6)
    )
    return f'<div class="bg">{_cine('flow')}<div class="pipe"></div>{gates}{caps}</div>'


def _scene_principles():
    return f"""<div class="bg">{_cine('react')}
  <div class="gear" style="left:-90px;top:-110px;width:340px;height:340px;--t:30s"></div>
  <div class="gear rev" style="left:120px;top:150px;width:190px;height:190px;--t:22s"></div>
  <div class="gear" style="right:-120px;bottom:-140px;width:420px;height:420px;--t:40s"></div>
  <div class="gear rev" style="right:190px;bottom:120px;width:150px;height:150px;--t:19s"></div>
</div>"""


def _scene_examples():
    cells = [(70, 90), (250, 40), (430, 120), (1470, 70), (1650, 150), (1560, 30),
             (90, 520), (260, 600), (1560, 560), (1720, 620)]
    body = "".join(
        f'<span class="hex" style="left:{x}px;top:{y}px;--t:{7 + (i % 5) * 1.7:.1f}s;'
        f'animation-delay:{i * .4:.1f}s"></span>'
        for i, (x, y) in enumerate(cells)
    )
    return f'<div class="bg" style="opacity:.75">{_cine('react')}{body}</div>'


def _scene_reactions():
    left = "".join(
        f'<span class="rdot" style="top:calc(50% + {y}px);--fx:-430px;'
        f'animation:rIn 10s cubic-bezier(.5,0,.3,1) infinite"></span>'
        for y in (-42, 42)
    )
    right = "".join(
        f'<span class="rdot" style="top:calc(50% + {y}px);--fx:430px;'
        f'animation:rIn 10s cubic-bezier(.5,0,.3,1) infinite"></span>'
        for y in (-42, 42)
    )
    prods = "".join(
        f'<span class="rdot" style="top:calc(50% + {y}px);--px:{x}px;'
        f'--py:{y*2}px;animation:prodOut 10s ease-out infinite"></span>'
        for x, y in ((-320, -30), (-170, 34), (170, -34), (320, 30))
    )
    return (f'<div class="bg">{_cine('react')}<div class="rx">{left}{right}'
            f'<span class="rflash"></span>{prods}</div></div>')


def _scene_sulfuric():
    bars = "".join(
        f'<span class="stagebar" style="left:{p}%;animation-delay:{i*.7}s"></span>'
        for i, p in enumerate((24, 50, 76))
    )
    drops = "".join(
        f'<span class="droplet" style="top:{78 + (i % 3) * 2}%;--t:9s;'
        f'animation-delay:{i*1.5:.1f}s"></span>'
        for i in range(6)
    )
    return (f'<div class="bg" style="opacity:.85">{_cine('drop')}{bars}'
            f'<div class="pipe" style="top:86%"></div>{drops}</div>')


def _scene_kyrgyzstan():
    chim = "".join(
        f'<span class="chimney" style="left:{x}%;--h:{h}px"></span>'
        for x, h in ((16, 250), (22, 190), (64, 280), (70, 210))
    )
    smoke = "".join(
        f'<span class="smoke" style="left:{x}%;bottom:{b}px;--dx:{dx}px;'
        f'--t:{t}s;animation-delay:{d:.1f}s"></span>'
        for x, b, dx, t, d in [
            (16, 240, 90, 10, 0), (16, 240, 60, 12, 4),
            (22, 180, -70, 11, 2), (64, 270, 100, 13, 1),
            (64, 270, 40, 9, 5), (70, 200, -80, 12, 3),
        ]
    )
    return f"""<div class="bg">{_cine('smog')}
  <svg class="mtn" viewBox="0 0 1920 560" preserveAspectRatio="none">
    <path d="M0 560 L0 360 L180 210 L330 330 L520 140 L700 330 L900 190 L1080 350
             L1280 170 L1460 330 L1650 220 L1920 380 L1920 560 Z"
          fill="#2fa08e" opacity=".30"/>
    <path d="M0 560 L0 440 L240 320 L430 420 L640 280 L860 420 L1080 320 L1320 440
             L1520 330 L1740 450 L1920 380 L1920 560 Z"
          fill="#3fc0aa" opacity=".22"/>
  </svg>
  {chim}{smoke}
</div>"""


def _scene_ecology():
    """Слева внизу — город с трубами, над ним стелется смог.

    Полоса .ground начинается на y≈800 из 1080 — ниже последнего абзаца,
    поэтому силуэты и дым не залезают под текст.
    """
    # (слева %, ширина, высота здания, период мерцания окон, сдвиг)
    blds = "".join(
        f'<span class="bld" style="left:{x}%;--w:{w}px;--h:{h}px;--b:{b}s;--bd:{d}s"></span>'
        for x, w, h, b, d in [
            (0, 104, 118, 7.0, 0.0), (6, 78, 158, 5.6, 1.2), (12, 92, 98, 8.2, 2.4),
            (17, 66, 134, 6.4, 0.6), (22, 116, 148, 7.6, 3.1), (28, 82, 110, 5.2, 1.8),
            (34, 98, 92, 8.8, 2.0), (40, 74, 142, 6.0, 4.2), (45, 90, 124, 7.2, 5.4),
        ]
    )
    # трубы на крышах: (% , высота здания, высота трубы, период качания)
    towers = "".join(
        f'<span class="ctower" style="left:{x}%;--bh:{bh}px;--th:{th}px;--t:{t}s"></span>'
        for x, bh, th, t in [
            (8.4, 158, 44, 7.5), (19.2, 134, 36, 6.2),
            (30.2, 148, 42, 8.4), (41.8, 142, 38, 7.0),
        ]
    )
    # дым выходит из устья труб (bottom считается от низа полосы)
    plumes = "".join(
        f'<span class="plume" style="left:{x}%;bottom:{b}px;--dx:{dx}px;'
        f'--t:{t}s;--pd:{d:.1f}s"></span>'
        for x, b, dx, t, d in [
            (8.9, 240, 74, 9.5, 0.0), (8.9, 240, 40, 11.0, 3.6),
            (30.7, 238, 92, 10.5, 1.4), (30.7, 238, 54, 12.5, 5.2),
            (19.7, 226, -60, 11.5, 2.6), (42.3, 232, 66, 10.0, 4.4),
        ]
    )
    # три слоя смога ползут вправо с разной скоростью
    smog = "".join(
        f'<span class="smog" style="--sm:{sm}px;--sw:{sw}px;--sh:{sh}px;'
        f'--t:{t}s;--sd:{d}s"></span>'
        for sm, sw, sh, t, d in [
            (26, 560, 140, 15, 0.0),
            (92, 460, 110, 18, 4.0),
            (48, 500, 124, 13, 8.0),
        ]
    )
    return (
        '<div class="bg">' + _cine('smog')
        + '<div class="ground">'
        + '<span class="haze"></span>'
        + '<div class="city">' + blds + towers + '</div>'
        + plumes + smog
        + '</div></div>'
    )

def _scene_jobs():
    icons = [
        ('left:8%;top:16%;width:120px;height:56px;border-radius:28px;'
         'background:rgba(29,107,95,.14);--t:8s'),
        ('right:9%;top:14%;width:96px;height:96px;border-radius:50%;'
         'border:10px dashed rgba(29,107,95,.16);--t:11s'),
        ('left:11%;bottom:14%;width:110px;height:64px;border-radius:8px;'
         'background:rgba(176,125,42,.14);--t:9.5s'),
        ('right:11%;bottom:16%;width:78px;height:110px;border-radius:12px;'
         'background:rgba(63,127,174,.14);--t:10.5s'),
    ]
    body = "".join(
        f'<span class="icon" style="{css};animation-delay:{i*.8:.1f}s"></span>'
        for i, css in enumerate(icons)
    )
    return f'<div class="bg">{_cine('flow')}{body}</div>'


def _scene_end():
    conv = "".join(
        f'<span class="conv" style="left:50%;top:50%;--sx:{sx}px;--sy:{sy}px;'
        f'--t:{t}s;animation-delay:{d:.1f}s"></span>'
        for sx, sy, t, d in [
            (-900, -420, 7, 0), (880, -380, 7.6, .5), (-820, 420, 8, 1),
            (860, 400, 7.2, 1.5), (-420, -520, 6.4, 2), (460, 500, 6.8, 2.5),
            (0, -560, 7.4, 3), (0, 540, 7, 3.5),
        ]
    )
    return f"""<div class="bg" style="opacity:.8">{_cine('react')}
  {conv}
  <div class="mflash" style="left:50%;top:50%"></div>
</div>"""


# --- катсцена: частицы разлетаются из центра при входе на слайд ---
_CINE_SETS = {
    "atom":  ((-900,-380),(880,-420),(-820,400),(860,430),(0,-520),(-460,460),(460,-460)),
    "react": ((-1000,-260),(1000,-300),(-940,320),(960,340),(0,-540),(0,540)),
    "flow":  ((-1040,0),(1040,0),(-520,-430),(520,430),(-520,430),(520,-430)),
    "smog":  ((-760,-440),(760,-460),(-700,420),(700,400),(0,-560),(180,520)),
    "drop":  ((-980,-220),(980,220),(-560,440),(560,-440),(0,520),(-980,260)),
}


def _cine(kind, color="#cbe86b"):
    pts = _CINE_SETS.get(kind, _CINE_SETS["react"])
    parts = "".join(
        f'<i style="--tx:{tx}px;--ty:{ty}px;--sz:{150 + (i % 3) * 70}px;'
        f'--c:{color};--cd:{i * 55}ms"></i>'
        for i, (tx, ty) in enumerate(pts)
    )
    return f'<div class="cine">{parts}</div>'


SCENES = {
    "cover": _scene_cover(),
    "plan": _scene_plan(),
    "what": _scene_what(),
    "raw": _scene_raw(),
    "stages": _scene_stages(),
    "principles": _scene_principles(),
    "examples": _scene_examples(),
    "reactions": _scene_reactions(),
    "sulfuric": _scene_sulfuric(),
    "kyrgyzstan": _scene_kyrgyzstan(),
    "ecology": _scene_ecology(),
    "jobs": _scene_jobs(),
    "end": _scene_end(),
}

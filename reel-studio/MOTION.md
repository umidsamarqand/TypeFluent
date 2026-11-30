# MOTION.md — MANDATORY motion rules for every reel

**Claude: read this whole file BEFORE writing any animation code, for any topic and any visual
style.** These rules are a requirement, not inspiration. They are independent of any previous
video: do **not** reuse earlier scenes as a design template (the engine in `poster-reel/` is only
a code base). Build a fresh motion plan for each new reel.

Why this file exists: by default AI-made animation is **linear and simultaneous** — every element
enters at the same time at constant speed and stops dead. That is exactly what makes it look like
"a presentation / slides on a screen recording". Professional motion is the opposite. The user
has rejected "slideshow" motion repeatedly. Treat each rule below as a hard requirement.

---

## 1. The seven rules

| # | Rule | One-line test |
|---|---|---|
| R1 | **Easing curves** — ease-in, ease-out, ease-in-out, **overshoot**. No linear motion. | Does anything move at constant speed (except loops/rotation)? → fail |
| R2 | **Pacing** — uneven speed. Fast action, long settle; scenes have different rhythms. | Do all elements/scenes take the same duration? → fail |
| R3 | **Slow-down** — slow arrivals. Everything decelerates into its resting place. | Does anything stop abruptly? → fail |
| R4 | **Anticipation** — a small pull-back before a big move. | Does a big move start without a wind-up? → fail |
| R5 | **Follow-through & overlap** — secondary parts keep moving after the main object stops, and lag behind it. | Does everything stop at the same instant? → fail |
| R6 | **Offset (stagger)** — group elements start one after another, never together. | Do 2+ siblings enter on the same frame? → fail |
| R7 | **Seamless transitions** — one shape morphs into the next; one line/element passes through every scene. | Is there a plain cut/fade between scenes? → fail |

Plus two global rules:
- **R8 Always alive:** no frame where nothing moves. Holds get slow drift (1–3 % scale or 10–30 px).
- **R9 No heartbeat:** do **not** pulse/zoom on every beat or pulse shapes rhythmically unless the
  user asks. Cuts may land on beats; the picture must not "thump".

---

## 2. Numbers to use (defaults — tune, but never go linear)

**Timing**
- Entrance: 0.45–0.70 s. Exit: 0.25–0.40 s (**exits are faster than entrances**).
- Hero move = fastest; secondary ≈ 70 % of hero speed; background ≈ 30 %.
- Scene durations must differ (e.g. 3.1 s, 5.4 s, 2.2 s, 4.0 s), driven by the voice/music — never equal.
- Per scene shape: **fast in (0.3–0.5 s) → slow drifting hold → accelerate out.**

**Easing choice**
- Entrances/arrivals: `easeOutExpo` or `easeOutBack` (overshoot 6–12 %, settle in ~0.25 s).
- Departures: `easeInCubic`.
- Camera moves, big slides, morphs: `easeInOutCubic` (slow-in AND slow-out).
- Playful pops: `easeInOutBack` (gives anticipation + overshoot in one curve).

**Anticipation (R4):** before a big move, travel **4–8 % the opposite way over 0.12–0.20 s**
(scale down / pull back / lean), hold ~1–2 frames, then launch. Landing = squash 3–6 % then settle.

**Offset (R6):** `delay = i * 0.05–0.09 s`; whole group finishes within ≈ 0.6 s. Order: reading order
or outward from the focal point. Optional decaying amplitude: `amp_i = A * 0.8^i`.

**Follow-through (R5):** secondary layers (shadow, rings, labels, particles, trailing line) use the
**same motion delayed by 2–6 frames (0.07–0.20 s)** with a softer spring, and keep moving
0.2–0.4 s after the main object settles. Nothing stops on the same frame as the hero.

**Seamless (R7):** see §5.

---

## 3. Toolkit (copy into the engine)

```js
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const lerp=(a,b,t)=>a+(b-a)*t;
// ---- easing (input x = 0..1) ----
const easeOutExpo=x=>x>=1?1:1-Math.pow(2,-10*clamp(x));
const easeInCubic=x=>{x=clamp(x);return x*x*x};
const easeInOutCubic=x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const easeOutBack=(x,c=1.70158)=>{x=clamp(x)-1;return 1+x*x*((c+1)*x+c)};            // overshoot
const easeInOutBack=x=>{x=clamp(x);const c1=1.70158,c2=c1*1.525;                        // anticipation+overshoot
  return x<.5?(Math.pow(2*x,2)*((c2+1)*2*x-c2))/2:(Math.pow(2*x-2,2)*((c2+1)*(x*2-2)+c2)+2)/2};
const spring=(x,k=7,w=10)=>x<=0?0:1-Math.exp(-k*x)*Math.cos(w*x);                      // wobble settle
// ---- offset / stagger ----
const stagger=(t,i,step=.07,dur=.55)=>clamp((t-i*step)/dur);                            // use with an ease
// ---- follow-through: evaluate the SAME motion later in time ----
const trail=(motionFn,t,lagSeconds)=>motionFn(t-lagSeconds);
// ---- shape morph: resample both polylines to N points then lerp ----
function resample(pts,n){const L=[0];for(let i=1;i<pts.length;i++)L.push(L[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]));
  const T=L[L.length-1],out=[];for(let k=0;k<n;k++){const d=T*k/(n-1);let j=1;while(j<L.length-1&&L[j]<d)j++;const f=(d-L[j-1])/Math.max(1e-6,L[j]-L[j-1]);
  out.push([lerp(pts[j-1][0],pts[j][0],f),lerp(pts[j-1][1],pts[j][1],f)])}return out}
const morph=(a,b,k,n=96)=>{const A=resample(a,n),B=resample(b,n);return A.map((p,i)=>[lerp(p[0],B[i][0],k),lerp(p[1],B[i][1],k)])};
```
Sub-frame accumulation (2–3 sub-samples per frame, averaged) gives real **motion blur** on fast
moves — keep it enabled.

---

## 4. Scene template (every scene follows these three phases)

```js
function scene(t /*local seconds*/, dur){
  // ENTER  (0 → ~0.6 s): staggered, anticipation → launch → overshoot → settle
  items.forEach((it,i)=>{
    const p = easeInOutBack(stagger(t,i,.07,.6));          // wind-up + overshoot, offset per item
    draw(it, p);
  });
  // HOLD   (always alive): slow drift + secondary follow-through
  const drift = easeInOutCubic(t/dur);                        // never static
  camera.scale = 1 + .02*drift;  camera.x = 18*drift;
  rings.draw(trail(heroMotion,t,.12));                        // lagging secondary layer
  // EXIT   (last ~0.3 s): accelerate out OR morph into the next scene's first element
  const x = clamp((t-(dur-.3))/.3);  hero.exit(easeInCubic(x));
}
```
**Definition of done per scene:** ≥ 1 anticipation, ≥ 1 overshoot/settle, every group staggered,
≥ 1 follow-through layer, continuous drift while held, and an exit that feeds the transition.

**Text:** words enter staggered (blur → sharp, rising from a mask line), the previous line exits
(up + blur) *as* the next one enters; text is never a static slide.

---

## 5. Seamless transitions (R7) — pick one per scene change

1. **Shape morph / match cut.** The last prominent shape of scene A has the same position, colour
   and size as the first shape of scene B; morph its parameters (radius, corner radius, vertices)
   over 0.4–0.6 s while the rest of the frame changes around it.
2. **Thread element.** One persistent element (dot, line, ring, ribbon) exists in **every**
   scene and travels continuously through all of them on one smooth path (`easeInOutCubic`
   between per-scene anchor points). The viewer's eye follows it across scene changes.
3. **Mask grow.** A shape from scene A expands to fill the frame and becomes the background of B.
4. **Momentum push.** Scene A exits in the direction of travel, scene B enters from that same
   direction with the same speed (motion continues across the cut) + motion blur.
5. **Zoom-through.** Camera pushes into a detail of A (easeIn) and emerges from a detail of B (easeOut).

Rules: transitions **overlap** the scenes by 0.3–0.5 s; the direction/momentum of motion must
carry over the cut; a plain fade or hard cut is never the only transition.

---

## 6. Plan BEFORE coding — write a motion script

Make this table first (per reel) and keep it in the response:

| Scene | Voice/beat anchor | Duration | Hero | Enter (stagger, anticipation) | Hold (drift + secondary) | Exit → transition | Thread position |
|---|---|---|---|---|---|---|---|

Durations come from the audio (phrase boundaries / music beats), so they will naturally be uneven.

---

## 7. QA protocol — required before delivering

1. **Frame strips:** for every transition and entrance, render stills at 6 fps over ±0.5 s and
   look at them. Check: wind-up visible? overshoot? things decelerating? group staggered?
2. **Velocity probe (automatic):** call `track(name,x,y)` for each key element inside scene code;
   render with a probe mode that dumps positions at 60 fps; analyse:
   ```python
   # flags: LINEAR = |speed| ~constant for >0.25 s while moving; STOP = speed drops >70 % in one frame
   import json,math
   d=json.load(open('probe.json'))                       # {name:[[t,x,y],...]}
   for n,s in d.items():
       v=[math.hypot(b[1]-a[1],b[2]-a[2])/(b[0]-a[0]) for a,b in zip(s,s[1:])]
       run=0
       for i in range(1,len(v)):
           if v[i]>20 and abs(v[i]-v[i-1])<.02*v[i]: run+=1
           else:
               if run>15: print(n,'LINEAR segment',round(s[i][0]-run/60,2),'s')
               run=0
           if v[i-1]>60 and v[i]<.3*v[i-1]: print(n,'ABRUPT STOP at',round(s[i][0],2),'s')
   ```
3. **Checklist in the final message** (honest pass/fail): R1…R9 each with ✅/❌ and what was done.
   If anything is ❌, fix it before delivering. State clearly what could **not** be verified
   (e.g. the audio was never heard).

---

## 8. Amateur tells = automatic fail

Linear moves · all elements entering on the same frame · hard cuts or plain fades between scenes ·
holds with nothing moving · equal scene durations · symmetric ease on everything · objects that
stop dead · text that just appears · scale-only entrances · beat-pulsing "heartbeat" · shadows/labels
frozen to a moving object (no lag).

---

## 9. Paste-ready prompt (use at the start of any animation task)

> Animate with easing curves (ease-in/out and overshoot, never linear), uneven pacing (fast action,
> long settle), slow arrivals, anticipation before big moves, follow-through and overlap on
> secondary elements, staggered offsets on every group, and seamless transitions (shape morph /
> one thread element passing through every scene). Keep something moving on every frame. Do not
> pulse on the beat. Plan a motion script table first, then verify with frame strips and a
> velocity probe, and report each rule as pass/fail.

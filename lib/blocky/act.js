// Acting: what makes the people move like game characters instead of statues. Pure functions of time.
//   act      (engine, end of every frame) one big pose per shot picked from the face, snapped and held; the speaker
//            nods on the words; listeners turn to whoever speaks; nobody is ever frozen
//   smooth   (engine) a pose that jumps inside a shot eases over ~0.15 s instead of snapping (cuts still snap)
//   unclip   (engine) an automatic gesture never hits anyone

import { collisions } from './check.js'
const D = (d) => (d * Math.PI) / 180
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
const sm = (x) => { x = cl(x); return x * x * (3 - 2 * x) }
const back = (x) => { x = cl(x); const k = 1.7; return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2 }   // overshoot a little, then settle
/** 0 → 1 over `a` s (with a small overshoot), held, back to 0 over the last `r` s of `dur`. */
const env = (te, dur, a = 0.25, r = 0.3) => (te < 0 || te > dur ? 0 : Math.min(back(te / a), sm((dur - te) / r)))
const hash = (...n) => { let h = 2166136261; for (const v of n) { h ^= Math.floor(v * 1000) | 0; h = Math.imul(h, 16777619) } return ((h >>> 0) % 10000) / 10000 }

const bare = (w) => String(w).toLowerCase().replace(/[^a-z]/g, '')

// set the parts of a pose the scene didn't set itself (the scene always wins)
function apply(c, pose, w = 1) {
  const P = c.posed ?? {}, J = c.joints, set = {}
  for (const k of Object.keys(pose)) if (!P[k]) set[k] = pose[k]
  for (const k of ['armL', 'armR']) if (set[k]) (c.autoArms ??= new Set()).add(k)
  if (set.torso) c.autoTorso = true
  if (w >= 1) { c.pose(set); return }
  const cur = { armL: J.sh.L, armR: J.sh.R, legL: J.hip.L, legR: J.hip.R }
  for (const [k, a] of Object.entries(set)) { const g = cur[k]; if (!g) continue; const mir = k === 'armR' || k === 'legR' ? -1 : 1
    g.rotation.x = g.rotation.x * (1 - w) + -D(a[0] ?? 0) * w; g.rotation.z = g.rotation.z * (1 - w) + mir * D(a[1] ?? 0) * w }
  if (set.head) { const n = J.neck.rotation; n.set(n.x * (1 - w) + D(set.head[0] ?? 0) * w, n.y * (1 - w) + D(set.head[1] ?? 0) * w, n.z * (1 - w) + D(set.head[2] ?? 0) * w) }
  if (set.torso) { const b = J.body.rotation; b.set(b.x * (1 - w) + D(set.torso[0] ?? 0) * w, b.y * (1 - w) + D(set.torso[1] ?? 0) * w, b.z * (1 - w) + D(set.torso[2] ?? 0) * w) }
  c.pose({})   // re-run the arm slide-out for the new arm angles
}
const lift = (c, y) => { if (y > 0.01) { c.root.position.y += y * c.root.scale.x; c.airborne = true } }

/** (engine) everyone on screen keeps acting. env = update()'s env; called by d.done() before the checks. */
export function act(env, cast, state, shotU = env.raw, shotN = 0) {
  const { globalT: t, raw, words = [], index = 0 } = env, camera = env.camera
  const vis = cast.filter((c) => c.root.visible && c.joints?.neck), speaker = vis.find((c) => c.talking)
  const busy = (c) => c.airborne || c.walking || c.touching || c.riding || c.sitting || c.emoting || c.still
  // the beat of the voice: a pulse on every spoken word, bigger for longer words
  let beat = 0; for (const w of words) { const x = raw - w.start; if (x < 0 || x > 1.2) continue; const amp = cl(bare(w.word).length / 5, 0.35, 1); beat = Math.max(beat, amp * (x < 0.09 ? sm(x / 0.09) : Math.exp(-(x - 0.09) / 0.3))) }
  // the lead: whoever speaks; in a narrated line, the person in the middle of the shot
  let who = speaker
  if (!speaker && words.length && vis.length && camera) { let best = 1e9; for (const c of vis) { const q = c.parts.torso.getWorldPosition(c.root.position.clone()).project(camera); const sc = Math.abs(q.x) + Math.abs(q.y) * 0.5 + (q.z > 1 ? 9 : 0); if (sc < best && sc < 1.6) { best = sc; who = c } } }
  const lead = who

  for (const c of vis) { c.autoArms = new Set(); c.autoTorso = false; c.added = [] }
  for (const c of vis) {
    if (busy(c)) continue
    const s = c.seed ?? 1, P = c.posed ?? {}, J = c.joints, add = (g, ax, v) => { g.rotation[ax] += v; c.added.push([g, ax, v]) }
    // held poses keep a tiny sway (never frozen, never fidgety)
    const br = Math.sin(t * 1.9 + s), br2 = Math.sin(t * 1.3 + s * 2)
    if (P.armL) add(J.sh.L, 'x', -D(2 * br)); if (P.armR) add(J.sh.R, 'x', -D(2 * br2))
    if (P.head) { add(J.neck, 'y', D(2 * br2)); add(J.neck, 'x', D(1.2 * br)) }
    if (P.torso) add(J.body, 'x', D(1.2 * br))
    // snap, then hold: one big pose per shot, picked from the face, reached in ~0.18 s with a little overshoot
    const fam = FAMILY[c.face] ?? 'neutral', te = Math.max(0, shotU), k = back(te / 0.18), sway = (a) => a * Math.sin(t * 1.6 + s), react = fam !== 'neutral'
    if (c === lead || react) {
      const pose = familyPose(fam, hash(s, index, shotN))
      const look = lead && c !== lead ? lookAt(c, vis, lead) : lookAt(c, vis, null) * 0.3
      const sc = (a) => a && [a[0] * k + sway(2), (a[1] ?? 0) * k]
      apply(c, { armL: sc(pose.armL ?? [3, 6]), armR: sc(pose.armR ?? [3, 6]), head: [(pose.head?.[0] ?? 0) * k + 3 * beatOf(c, speaker, beat) + sway(1.5), look + (pose.head?.[1] ?? 0) * k, (pose.head?.[2] ?? 0) * k + sway(2)], torso: [(pose.torso?.[0] ?? 0) * k + sway(1), (pose.torso?.[1] ?? 0) * k + (lead && c !== lead ? cl(look * 0.25, -12, 12) : 0), (pose.torso?.[2] ?? 0) * k] })
    } else if (lead) {
      // listening: turn to whoever talks (or whoever the story is about), held
      const yaw = lookAt(c, vis, lead)
      apply(c, { head: [sway(1.5), yaw, sway(2)], torso: [0, cl(yaw * 0.25, -12, 12), sway(1)], armL: [sway(2), 5], armR: [-sway(2), 5] })
    } else apply(c, { head: [sway(1.5), sway(3), 0], torso: [sway(1), 0, 0], armL: [sway(2), 5], armR: [-sway(2), 5] })
  }
}
const beatOf = (c, speaker, beat) => (c === speaker ? beat : 0)

// the face says how the body reacts (the game look: one big pose per shot)
const FAMILY = {}
for (const [fam, faces] of Object.entries({ shock: 'shock scream scared stare oh freezing', happy: 'happy grin epic laugh xd star love cute shine lash',
  angry: 'angry mad sharp teeth shout determined fang fangs', sad: 'sad cry tear frown', worried: 'worried sweat dizzy spiral', smug: 'smirk cool wink tongue cat buck' })) for (const f of faces.split(' ')) FAMILY[f] = fam
function familyPose(fam, r) {
  const pick = (...o) => o[Math.floor(r * o.length) % o.length]
  switch (fam) {
    case 'shock': return { armL: [72, 62], armR: [72, 62], head: [-8, 0, 0], torso: [-6, 0, 0] }                                   // arms flung up and out
    case 'happy': return pick({ armL: [148, 30], armR: [148, 30], head: [-10, 0, 0], torso: [-4, 0, 0] }, { armR: [152, 14], armL: [10, 10], head: [-6, 0, 6] })   // V up / one arm up
    case 'angry': return pick({ armR: [92, 4], armL: [-4, 6], torso: [8, -8, 0], head: [6, 0, 0] }, { armL: [92, 4], armR: [-4, 6], torso: [8, 8, 0], head: [6, 0, 0] })      // jabbing a finger, leaning in
    case 'sad': return { armL: [146, 8], armR: [146, 8], head: [16, 0, 0], torso: [8, 0, 0] }                                       // hands to face
    case 'worried': return { armL: [165, 26], armR: [165, 26], head: [4, 0, 0] }                                                    // hands on head
    case 'smug': return { armR: [-8, 42], armL: [12, 8], head: [-4, 0, 10], torso: [0, 8, 0] }                                       // hand on hip, head tilted
    default: return pick({ armR: [76, 16], head: [0, 0, 4] }, { armL: [38, 52], armR: [38, 52], head: [-3, 0, 0] }, { armR: [92, 4], torso: [4, -8, 0] }, { armL: [64, 16], head: [0, 0, -4] })   // explain / present / point
  }
}

// degrees of head turn for c to look at the speaker (0 when there's nobody else to look at)
function lookAt(c, vis, speaker) {
  const o = speaker && speaker !== c ? speaker : vis.find((x) => x !== c && x.root.position.distanceTo(c.root.position) < 14); if (!o) return 0
  const yaw = c.root.rotation.y, dx = o.root.position.x - c.root.position.x, dz = o.root.position.z - c.root.position.z
  const lx = dx * Math.cos(yaw) - dz * Math.sin(yaw), lz = dx * Math.sin(yaw) + dz * Math.cos(yaw)
  return cl((Math.atan2(lx, lz) * 180) / Math.PI, -50, 50)
}

/** (engine) A pose that jumps inside one shot eases out over ~0.15 s (inertialization). Cuts and non-consecutive frames snap. */
export function smooth(cast, state, t, fps, cut) {
  const mem = (state.inertia ??= {}), dt = 1 / (fps || 30), decay = Math.exp(-dt / 0.05)   // ~0.15 s: poses snap, like the game
  for (const c of cast) { const J = c.joints; if (!J?.neck || !c.root.visible) { delete mem[c.name]; continue }
    const gs = [J.sh.L, J.sh.R, J.neck, J.body], tgt = []   // not the legs: their angle sets where the feet touch the ground
    for (const g of gs) tgt.push(g.rotation.x, g.rotation.y, g.rotation.z)
    const m = mem[c.name], fresh = !m || cut || Math.abs(t - m.t - dt) > dt * 0.5 || c.airborne || (c.root.position.distanceTo(m.pos) > 1.5)
    if (fresh) { mem[c.name] = { t, tgt, d: tgt.map(() => 0), off: tgt.map(() => 0), out: tgt.slice(), pos: c.root.position.clone() }; continue }
    const off = m.off, out = []
    for (let i = 0; i < tgt.length; i++) { const dl = tgt[i] - m.tgt[i]
      if (Math.abs(dl) > 0.3 && Math.abs(dl) > 2.5 * Math.abs(m.d[i]) + 0.1) off[i] = m.out[i] - tgt[i]   // a snap: start easing from where it was
      else off[i] *= decay
      if (Math.abs(off[i]) < 1e-3) off[i] = 0; out.push(tgt[i] + off[i]); m.d[i] = dl }
    gs.forEach((g, j) => g.rotation.set(out[j * 3], out[j * 3 + 1], out[j * 3 + 2]))
    c.pose({})   // keep the arm slide-out in step with the eased arms
    Object.assign(m, { t, tgt, out, pos: c.root.position.clone() })
  }
}

/** (engine) An arm the acting layer moved must never hit anyone: if it does, it drops back to the side. */
export function unclip(cast) {
  const vis = cast.filter((c) => c.root.visible && c.joints?.neck)
  for (let pass = 0; pass < 2; pass++) { const iss = collisions(vis, -1e9); if (!iss.length) return
    for (const x of iss) { const m = /^(\S+): (\S+) in (\S+)$/.exec(x); if (!m) continue
      for (const name of [m[1], m[3]]) { const c = vis.find((v) => v.name === name); if (!c?.autoArms?.size && !c?.autoTorso && !c?.added?.length) continue
        for (const [g, ax, v] of c.added ?? []) g.rotation[ax] -= v; c.added = []
        if (c.autoTorso) { c.joints.body.rotation.set(0, 0, 0); c.autoTorso = false }
        for (const k of c.autoArms ?? []) { const g = k === 'armL' ? c.joints.sh.L : c.joints.sh.R; g.rotation.set(-D(4), 0, (k === 'armL' ? 1 : -1) * D(8)) }
        c.autoArms?.clear(); c.pose({}) } } }
}

import { setThree, Classic, world, grade, loadMouth, renderShot, loadFonts, direct, captions } from '../lib/blocky/index.js'
export default {
  async create({ THREE, scene }) {
    setThree(THREE); await loadFonts()
    const w = world({ kind: 'city', seed: 19 }); scene.add(w.root); scene.fog = w.fog
    const kid = Classic({ name: 'kid', skin: '#d3ab88', top: { kind: 'hoodie', color: '#14965f' }, pants: { kind: 'jeans' }, hair: { style: 'messy', color: '#231d1c' } })
    const elder = Classic({ name: 'elder', skin: '#c99a72', top: { kind: 'hoodie', color: '#f2ead8' }, pants: { kind: 'jeans' }, hair: { style: 'messy', color: '#e8e8e8' } })
    scene.add(kid.root); scene.add(elder.root)
    return { kid, elder, all: [kid, elder], mood: w.mood, mouth: await loadMouth() }
  },
  update(env) {
    const { state: S, index: k } = env, d = direct(env, S.all)
    const faces = ['neutral', 'sad', 'worried', 'neutral', 'neutral', 'smile', 'smile', 'happy']
    d.show(S.kid, 0, 0, 0, 0, faces[k]); d.talk(S.kid); d.pop(S.kid)
    if (k >= 3) d.show(S.elder, 3.2, 0, -2.5, -20, k >= 6 ? 'happy' : 'smile')
    d.shot(k === 1 || k === 2 ? 'face' : 'medium', S.kid, { side: k % 2 ? -16 : 14 })
    if (k === 5) d.burst('sparkle', 0.4, [0, 4, 1], { n: 26 })
    if (k === 7) { d.burst('confetti', 0.5, [0, 5, 0], { n: 40 }); d.hop(S.kid) }
    S.mood('day', [0, 0, 0])
    d.done()
  },
  render({ renderer, scene, camera, state }) { renderer.toneMapping = 0; renderShot(renderer, scene, camera, { dof: state.dof }) },
  overlay(env) { grade(env.ctx, env.W, env.H, { look: env.state.tone ?? 'none' }); captions(env) },
}

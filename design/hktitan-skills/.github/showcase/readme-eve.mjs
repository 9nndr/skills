// Draws skills/khe-eve/assets/flow.svg. Meant to live at .github/showcase/readme-eve.mjs.
import { svg, node, edge, write } from './khe-figure.mjs'

const id = 'khe-eve-flow'
const W = 188, H = 56, X = [32, 248, 464, 680], Y1 = 64, Y2 = 192
const mid = (y) => y + H / 2
const body = `
  <text class="caps" x="32" y="40">NO MODEL CREDENTIAL NEEDED</text>
  <text class="caps" x="32" y="168">NEEDS A MODEL CREDENTIAL</text>
${edge(`M${X[0] + W} ${mid(Y1)} H${X[1]}`, id)}
${edge(`M${X[1] + W} ${mid(Y1)} H${X[2]}`, id)}
${edge(`M${X[2] + W} ${mid(Y1)} H${X[3]}`, id)}
${edge(`M${X[3] + W / 2} ${Y1 + H} V${Y2}`, id)}
${edge(`M${X[3]} ${mid(Y2)} H${X[2] + W}`, id)}
${edge(`M${X[2]} ${mid(Y2)} H${X[1] + W}`, id)}
${edge(`M${X[1]} ${mid(Y2)} H${X[0] + W}`, id)}
${node({ x: X[0], y: Y1, w: W, name: 'eve-check --gate', sub: 'static faults in agent/' })}
${node({ x: X[1], y: Y1, w: W, name: 'npm run typecheck', sub: 'eve build checks no types' })}
${node({ x: X[2], y: Y1, w: W, name: 'eve info --json', sub: 'ready, your file listed' })}
${node({ x: X[3], y: Y1, w: W, name: 'eve build', sub: 'compiles and bundles' })}
${node({ x: X[3], y: Y2, w: W, name: 'eve dev --no-ui', sub: 'wait for [DEV] ready at' })}
${node({ x: X[2], y: Y2, w: W, name: 'one real turn', sub: 'turn.settled, completed', cls: 'strong', on: true })}
${node({ x: X[1], y: Y2, w: W, name: 'eve eval --strict', sub: 'behaviour and content' })}
${node({ x: X[0], y: Y2, w: W, name: 'handover', sub: 'Gate, Ran, Not verified' })}
  <text class="callout" x="32" y="288">Stop at the first failure. With no credential the turn is inconclusive for the model, never a pass.</text>`

write('skills/khe-eve/assets/flow.svg', svg(id, 896, 312, 'How khe-eve verifies an eve change',
  'Four cheap steps that need no model credential (the gate, the typecheck, eve info, eve build), then the headless dev server, one real turn over HTTP and the evals, ending in a handover', body))

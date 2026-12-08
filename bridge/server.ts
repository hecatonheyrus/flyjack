// Headless JSON-lines bridge to the unmodified blackjack engine.
//
// The fly decides only HIT or STAND. Everything else in a round is a FIXED
// table procedure that never looks at the cards to choose: bet the minimum,
// decline insurance and even money, never double, split or surrender, refill
// the bankroll when it cannot cover the minimum bet. These are task
// restrictions, documented in docs/PROTOCOL.md; they are not fly decisions.
//
// Commands (one JSON object per line on stdin, one reply per line on stdout):
//   {"cmd":"new","seed":123}        fresh seeded shoe and bankroll
//   {"cmd":"deal"}                  start the next round
//   {"cmd":"act","action":"HIT"}    or "STAND"; only during the player's turn
import { evaluate, initialState, reducer, RULES, seededRng, type Action, type GameState, type Rng } from '@engine/index'
import { createInterface } from 'node:readline'

let rng: Rng | undefined
let state: GameState | undefined
let round = 0

function apply(a: Action): void {
  state = reducer(state!, a, rng!)
}

function observation() {
  const s = state!
  const hand = s.hands[0]
  const value = hand ? evaluate(hand.cards) : undefined
  const up = s.dealer.cards[0]
  return {
    round,
    phase: s.phase,
    decision_pending: s.phase === 'playerTurn' && hand?.status === 'active',
    player: hand ? { cards: hand.cards.map((c) => c.rank + c.suit), total: value!.total, soft: value!.soft, bust: value!.isBust } : null,
    dealer_up: up ? { rank: up.rank, value: up.rank === 'A' ? 11 : ['J', 'Q', 'K', '10'].includes(up.rank) ? 10 : Number(up.rank) } : null,
    // Signed result for the round in units of the bet (1 = won one bet).
    result: s.phase === 'settled' && hand ? (hand.net ?? 0) / hand.bet : null,
    outcome: s.phase === 'settled' && hand ? hand.outcome ?? null : null,
    dealer_final: s.phase === 'settled' ? s.dealer.cards.map((c) => c.rank + c.suit) : null,
  }
}

function handle(msg: { cmd: string; seed?: number; action?: string }) {
  switch (msg.cmd) {
    case 'new': {
      if (!Number.isInteger(msg.seed)) throw new Error('integer seed required')
      rng = seededRng(msg.seed!)
      state = initialState(rng)
      round = 0
      return { ok: true, rules: RULES, ...observation() }
    }
    case 'deal': {
      if (!state) throw new Error('call new first')
      if (state.phase === 'settled') apply({ type: 'NEXT_ROUND' })
      if (state.phase !== 'betting') throw new Error(`cannot deal in phase ${state.phase}`)
      if (state.pendingBet > 0) apply({ type: 'CLEAR_BET' })
      if (state.balance < RULES.minBet * 2) apply({ type: 'REFILL' })
      apply({ type: 'ADD_CHIP', value: RULES.minBet as 10 })
      apply({ type: 'DEAL' })
      round++
      if (state.phase === 'insurance') {
        apply(state.evenMoney.offered ? { type: 'EVEN_MONEY', take: false } : { type: 'INSURANCE', take: false })
      }
      return { ok: true, ...observation() }
    }
    case 'act': {
      if (msg.action !== 'HIT' && msg.action !== 'STAND') throw new Error('only HIT or STAND')
      if (!observation().decision_pending) throw new Error('no decision pending')
      apply({ type: msg.action })
      return { ok: true, ...observation() }
    }
    default:
      throw new Error(`unknown command ${msg.cmd}`)
  }
}

const rl = createInterface({ input: process.stdin })
rl.on('line', (line) => {
  let reply: unknown
  try {
    reply = handle(JSON.parse(line))
  } catch (e) {
    reply = { ok: false, error: e instanceof Error ? e.message : String(e) }
  }
  process.stdout.write(JSON.stringify(reply) + '\n')
})

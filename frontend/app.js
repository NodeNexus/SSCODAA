'use strict'

const $ = id => document.getElementById(id)
const rupees = amount => `₹${Number(amount).toLocaleString('en-IN')}`
const STORE = 'ssco-basket'

let sample = null
let basket = null // { shops: { id: { name, fee, free_from } }, items: [{ name, want, prices }], budget }
let answered = 0

function element (tag, attributes = {}, ...children) {
  const node = document.createElement(tag)
  for (const [name, value] of Object.entries(attributes)) {
    if (name in node) node[name] = value
    else node.setAttribute(name, value)
  }
  node.append(...children)
  return node
}

/** A number box that writes back into the basket. Empty means "no value". */
function numberBox (label, value, onChange, attributes = {}) {
  const box = element('input', { type: 'number', min: '0', step: '1', inputMode: 'numeric', value: value ?? '', ariaLabel: label, ...attributes })
  box.addEventListener('input', () => { onChange(box.value === '' ? null : Number(box.value)); changed() })
  return box
}

function drawShops () {
  const row = element('tr', {}, element('th', { scope: 'col' }, 'Item'))
  for (const [id, shop] of Object.entries(basket.shops)) {
    row.append(element('th', { scope: 'col' },
      element('span', { className: 'shop' }, shop.name),
      element('span', { className: 'rule' },
        'Delivery', numberBox(`Delivery fee at ${shop.name}`, shop.fee, value => { basket.shops[id].fee = value ?? 0 }),
        'Free from', numberBox(`Free delivery at ${shop.name} from`, shop.free_from, value => { basket.shops[id].free_from = value ?? 0 }))))
  }
  row.append(element('th', { scope: 'col', className: 'score' }, 'Score'), element('th', {}, ''))
  $('shops').replaceChildren(row)
}

function drawItems () {
  $('items').replaceChildren(...basket.items.map((item, index) => {
    const name = element('input', { value: item.name, placeholder: 'Item name', maxLength: 80, ariaLabel: `Name of item ${index + 1}` })
    name.addEventListener('input', () => { item.name = name.value; changed() })
    const row = element('tr', {}, element('th', { scope: 'row' }, name))
    for (const [id, shop] of Object.entries(basket.shops)) {
      const cell = element('td', {}, numberBox(`${item.name || `Item ${index + 1}`} at ${shop.name}`, item.prices[id], value => {
        if (value === null) delete item.prices[id]
        else item.prices[id] = value
      }))
      cell.dataset.shop = id
      row.append(cell)
    }
    const score = element('select', { ariaLabel: `How much ${item.name || `item ${index + 1}`} is needed` },
      ...[5, 4, 3, 2, 1].map(value => element('option', { value, selected: value === item.want }, String(value))))
    score.addEventListener('change', () => { item.want = Number(score.value); changed() })
    const remove = element('button', { type: 'button', className: 'remove', ariaLabel: `Remove ${item.name || `item ${index + 1}`}` }, 'Remove')
    remove.addEventListener('click', () => { basket.items.splice(index, 1); drawItems(); changed() })
    row.append(element('td', { className: 'score' }, score), element('td', {}, remove))
    return row
  }))
}

let timer
function changed () {
  clearTimeout(timer)
  timer = setTimeout(solve, 250)
}

async function solve () {
  try { localStorage.setItem(STORE, JSON.stringify(basket)) } catch { /* private window: the basket is just not kept */ }
  if (!basket.items.length) {
    $('result').hidden = true
    return complain('The basket is empty. Add an item, or load the sample to see how it works.')
  }
  const ticket = ++answered
  try {
    const response = await fetch('api/optimize', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(basket) })
    const answer = await response.json()
    if (ticket !== answered) return // a newer basket is already being worked out
    if (!response.ok) return complain(answer.error)
    complain('')
    show(answer)
  } catch {
    complain('The program behind this page is not answering. Is it still running?')
  }
}

function complain (message) {
  $('problem').textContent = message
  $('problem').hidden = !message
}

function show (answer) {
  $('result').hidden = false
  $('total').textContent = rupees(answer.best.total)

  const lines = []
  const overGreedy = answer.greedy.total - answer.best.total
  lines.push(overGreedy > 0
    ? [element('b', {}, `${rupees(overGreedy)} less`), ` than taking the cheapest shop for every item, which comes to ${rupees(answer.greedy.total)} once ${rupees(answer.greedy.delivery)} of delivery is added.`]
    : ['Taking the cheapest shop for every item happens to be the best split here.'])
  if (answer.single) {
    const shop = basket.shops[answer.single.shop].name
    const overSingle = answer.single.total - answer.best.total
    lines.push(overSingle > 0
      ? [element('b', {}, `${rupees(overSingle)} less`), ` than buying everything at ${shop} (${rupees(answer.single.total)}), the cheapest shop that sells it all.`]
      : [`Buying everything at ${shop} costs the same.`])
  } else {
    lines.push(['No single shop sells all of these.'])
  }
  $('savings').replaceChildren(...lines.map(line => element('li', {}, ...line)))

  $('receipts').replaceChildren(...answer.best.orders.map(order => {
    const list = element('dl')
    for (const item of order.items) list.append(element('dt', {}, item.name), element('dd', {}, rupees(item.price)))
    list.append(
      element('dt', { className: 'sum' }, 'Delivery'), element('dd', { className: 'sum' }, order.delivery ? rupees(order.delivery) : 'free'),
      element('dt', { className: 'big' }, 'Total'), element('dd', { className: 'big' }, rupees(order.total)))
    return element('article', { className: 'receipt' }, element('h3', {}, basket.shops[order.shop].name), list)
  }))

  // Mark the chosen price in the table. Items are matched in order, because two items may share a name.
  const waiting = answer.best.orders.flatMap(order => order.items.map(item => ({ ...item, shop: order.shop })))
  basket.items.forEach((item, index) => {
    const name = item.name.replace(/\s+/g, ' ').trim()
    const at = waiting.findIndex(entry => entry.name === name && item.prices[entry.shop] === entry.price)
    const [match] = at < 0 ? [] : waiting.splice(at, 1)
    for (const cell of $('items').children[index].querySelectorAll('[data-shop]')) cell.classList.toggle('chosen', cell.dataset.shop === match?.shop)
  })

  showBudget(answer.budget)
  showHow(answer)
}

function showBudget (budget) {
  if (!budget) return $('budget-result').replaceChildren()
  const { whole, ceiling, amount } = budget
  $('budget-result').replaceChildren(
    whole.chosen.length
      ? element('div', {}, element('p', {}, `With ${rupees(amount)}, buy these for ${rupees(whole.cost)}:`), element('ul', {}, ...whole.chosen.map(name => element('li', {}, name))))
      : element('p', {}, `Nothing in the basket costs ${rupees(amount)} or less.`),
    element('p', { className: 'note' }, `Score ${whole.score}. This is a 0/1 knapsack, solved with dynamic programming. If items could be cut up, the best possible score would be ${ceiling.score}.`))
}

function showHow ({ search, ranking, warehouses, trip, network }) {
  $('how-split').textContent = `There are ${search.combinations.toLocaleString('en-IN')} ways to split this basket. ` +
    `The search looked at ${search.branches.toLocaleString('en-IN')} partial baskets and gave up on the rest, because they could no longer beat the best one found.`
  $('meter').firstElementChild.style.width = `${Math.min(100, search.branches / search.combinations * 100)}%`
  $('how-sort').textContent = `Items in order of value for money, meaning rupees per point of score. It took ${ranking.comparisons} comparisons.`
  $('ranking').replaceChildren(...ranking.items.map(name => element('li', {}, name)))

  if (warehouses.length < 2) {
    $('how-trip').textContent = 'Everything comes from one warehouse, so there is no route to plan.'
    $('how-network').textContent = ''
    $('edges').replaceChildren()
    return drawMap(warehouses, [], [])
  }
  const city = index => warehouses[index].city
  $('how-trip').replaceChildren(element('span', { className: 'key trip' }), element('b', {}, 'Held-Karp: '),
    `one van that visits every warehouse and returns drives at least ${trip.distance.toLocaleString('en-IN')} km: ${trip.order.map(city).join(', ')}.`)
  $('how-network').replaceChildren(element('span', { className: 'key network' }), element('b', {}, 'Kruskal: '),
    `the shortest set of links that connects them all is ${network.distance.toLocaleString('en-IN')} km. It takes links from shortest to longest and skips any that would close a loop.`)
  $('edges').replaceChildren(...network.steps.map(step => element('li', { className: step.used ? 'yes' : 'no' },
    `${city(step.from)} to ${city(step.to)}, ${step.length.toLocaleString('en-IN')} km: ${step.used ? 'used' : 'skipped, already connected'}`)))
  drawMap(warehouses, trip.order, network.steps.filter(step => step.used))
}

function drawMap (places, order, links) {
  const ns = 'http://www.w3.org/2000/svg'
  const shape = (tag, attributes, text) => {
    const node = document.createElementNS(ns, tag)
    for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value)
    if (text) node.textContent = text
    return node
  }
  // India spans roughly 8° to 34° north and 68° to 90° east
  const x = place => 30 + (place.lon - 69) / 18 * 260
  const y = place => 290 - (place.lat - 9) / 22 * 260
  const seen = new Set()
  $('map').replaceChildren(
    ...links.map(({ from, to }) => shape('line', { class: 'network', x1: x(places[from]), y1: y(places[from]), x2: x(places[to]), y2: y(places[to]) })),
    shape('polyline', { class: 'trip', points: order.map(index => `${x(places[index])},${y(places[index])}`).join(' ') }),
    ...places.map(place => shape('circle', { cx: x(place), cy: y(place), r: 6 })),
    ...places.filter(place => !seen.has(place.city) && seen.add(place.city)).map(place => shape('text', { x: x(place) + 11, y: y(place) + 4 }, place.city)))
}

function use (next) {
  basket = structuredClone(next)
  $('budget').value = basket.budget ?? ''
  drawShops()
  drawItems()
  solve()
}

function restore () {
  try {
    const saved = JSON.parse(localStorage.getItem(STORE))
    return saved?.items?.length && saved.shops ? saved : null
  } catch { return null }
}

$('add').addEventListener('click', () => {
  basket.items.push({ name: '', want: 3, prices: {} })
  drawItems()
  $('items').lastElementChild.querySelector('input').focus()
})
$('sample').addEventListener('click', () => use({ ...sample, budget: 1500 }))
$('clear').addEventListener('click', () => use({ ...basket, items: [] }))
$('budget').addEventListener('input', () => { basket.budget = $('budget').value === '' ? null : Number($('budget').value); changed() })

fetch('api/sample').then(response => response.json()).then(data => {
  sample = data
  use(restore() ?? { ...sample, budget: 1500 })
}).catch(() => complain('The program behind this page is not answering. Is it still running?'))

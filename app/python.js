// Stands in for the server. The sample is answered from a prepared result. After the first change,
// the Python code of the project is loaded into the browser and does the work.
(() => {
  const FILES = ["server.py","sample.py","algorithms/knapsack.py","algorithms/merge_sort.py","algorithms/routes.py","algorithms/split.py","algorithms/__init__.py"];
  const { sample, answer } = {"sample":{"shops":{"amazon":{"name":"Amazon","fee":40,"free_from":499,"city":"Mumbai","lat":19.08,"lon":72.88},"flipkart":{"name":"Flipkart","fee":50,"free_from":500,"city":"Bengaluru","lat":12.97,"lon":77.59},"meesho":{"name":"Meesho","fee":25,"free_from":300,"city":"Jaipur","lat":26.91,"lon":75.79},"snapdeal":{"name":"Snapdeal","fee":49,"free_from":599,"city":"New Delhi","lat":28.61,"lon":77.21},"myntra":{"name":"Myntra","fee":79,"free_from":999,"city":"Hyderabad","lat":17.38,"lon":78.49}},"items":[{"name":"Electric kettle","want":5,"prices":{"amazon":699,"flipkart":679,"snapdeal":720}},{"name":"Cotton bedsheet","want":4,"prices":{"amazon":449,"flipkart":465,"meesho":389,"snapdeal":420,"myntra":599}},{"name":"Extension board","want":5,"prices":{"amazon":349,"flipkart":329,"snapdeal":345}},{"name":"Study lamp","want":4,"prices":{"amazon":399,"flipkart":425,"meesho":375,"snapdeal":410}},{"name":"Notebooks, pack of 6","want":3,"prices":{"amazon":240,"flipkart":235,"meesho":229,"snapdeal":219}},{"name":"Wired earphones","want":2,"prices":{"amazon":299,"flipkart":289,"meesho":285,"snapdeal":280,"myntra":349}},{"name":"Plain T-shirt","want":2,"prices":{"amazon":329,"flipkart":319,"meesho":310,"snapdeal":315,"myntra":299}},{"name":"Steel water bottle","want":3,"prices":{"amazon":379,"flipkart":385,"meesho":399,"snapdeal":369}}]},"answer":{"best":{"orders":[{"shop":"flipkart","items":[{"name":"Electric kettle","price":679},{"name":"Extension board","price":329}],"goods":1008,"delivery":0,"total":1008},{"shop":"meesho","items":[{"name":"Cotton bedsheet","price":389},{"name":"Study lamp","price":375},{"name":"Plain T-shirt","price":310}],"goods":1074,"delivery":0,"total":1074},{"shop":"snapdeal","items":[{"name":"Notebooks, pack of 6","price":219},{"name":"Wired earphones","price":280},{"name":"Steel water bottle","price":369}],"goods":868,"delivery":0,"total":868}],"goods":2950,"delivery":0,"total":2950},"greedy":{"orders":[{"shop":"flipkart","items":[{"name":"Electric kettle","price":679},{"name":"Extension board","price":329}],"goods":1008,"delivery":0,"total":1008},{"shop":"meesho","items":[{"name":"Cotton bedsheet","price":389},{"name":"Study lamp","price":375}],"goods":764,"delivery":0,"total":764},{"shop":"snapdeal","items":[{"name":"Notebooks, pack of 6","price":219},{"name":"Wired earphones","price":280},{"name":"Steel water bottle","price":369}],"goods":868,"delivery":0,"total":868},{"shop":"myntra","items":[{"name":"Plain T-shirt","price":299}],"goods":299,"delivery":79,"total":378}],"goods":2939,"delivery":79,"total":3018},"single":{"shop":"snapdeal","total":3078},"search":{"branches":104,"combinations":72000},"ranking":{"items":["Extension board","Notebooks, pack of 6","Study lamp","Cotton bedsheet","Steel water bottle","Electric kettle","Wired earphones","Plain T-shirt"],"comparisons":15,"merges":[{"left":1,"right":1,"comparisons":1},{"left":1,"right":1,"comparisons":1},{"left":2,"right":2,"comparisons":2},{"left":1,"right":1,"comparisons":1},{"left":1,"right":1,"comparisons":1},{"left":2,"right":2,"comparisons":3},{"left":4,"right":4,"comparisons":6}]},"warehouses":[{"name":"Flipkart","city":"Bengaluru","lat":12.97,"lon":77.59},{"name":"Meesho","city":"Jaipur","lat":26.91,"lon":75.79},{"name":"Snapdeal","city":"New Delhi","lat":28.61,"lon":77.21}],"trip":{"order":[0,2,1,0],"distance":3536,"states":5},"network":{"steps":[{"from":1,"to":2,"length":235,"used":true},{"from":0,"to":1,"length":1561,"used":true}],"distance":1796},"budget":{"amount":1500,"whole":{"chosen":["Cotton bedsheet","Extension board","Study lamp","Notebooks, pack of 6"],"score":16,"cost":1312,"left":188},"ceiling":{"score":17.53,"steps":[{"name":"Extension board","share":1},{"name":"Notebooks, pack of 6","share":1},{"name":"Study lamp","share":1},{"name":"Cotton bedsheet","share":1},{"name":"Steel water bottle","share":0.509}]}}}};
  const PLACES = ['https://cdn.jsdelivr.net/npm/pyodide@314.0.8/', 'https://unpkg.com/pyodide@314.0.8/'];
  const reply = (status, data) => ({ ok: status < 400, status, json: async () => structuredClone(data) });
  const get = window.fetch.bind(window);
  // The page may write the same basket in another order, so compare the parts that matter.
  const key = ({ shops, items, budget }) => JSON.stringify([Object.entries(shops).map(([id, shop]) => [id, shop.fee, shop.free_from]), items.map((item) => [item.name, item.want, Object.entries(item.prices)]), budget ?? null]);
  const prepared = key({ ...sample, budget: 1500 });
  let python = null;

  const note = document.createElement('p');
  note.setAttribute('role', 'status');
  note.style.cssText = 'position:fixed;inset:auto auto 16px 16px;z-index:9;margin:0;padding:12px 18px;background:#111;color:#fff;font:15px/1.4 system-ui,sans-serif;border-radius:8px';
  const say = (text) => { note.textContent = text; if (text) document.body.append(note); else note.remove(); };

  /** Both places have the same Python. The one that is quicker with the first file gets the job, the other one steps in if it fails. */
  async function anyPython() {
    const load = async (indexURL) => (await import(`${indexURL}pyodide.mjs`)).loadPyodide({ indexURL });
    const over = new AbortController();
    const first = await Promise.any(PLACES.map(async (place) => {
      const response = await get(`${place}pyodide.asm.mjs`, { signal: over.signal });
      if (!response.ok) throw new Error(`${place}: ${response.status}`);
      await response.arrayBuffer();
      return place;
    }));
    over.abort();
    return load(first).catch(() => load(PLACES.find((place) => place !== first)));
  }

  async function start() {
    say('Loading Python for the first change. This takes a few seconds …');
    const [py, ...sources] = await Promise.all([anyPython(), ...FILES.map((name) => get(`python/${name}`).then((response) => response.text()))]);
    py.FS.mkdirTree('/cart/algorithms');
    FILES.forEach((name, i) => py.FS.writeFile(`/cart/${name}`, sources[i]));
    const solve = py.runPython(`
import json, sys
sys.path.insert(0, "/cart")
import server

def solve(text):
    try:
        return json.dumps([200, server.optimise(json.loads(text))])
    except server.BadRequest as problem:
        return json.dumps([400, {"error": str(problem)}])
solve`);
    say('');
    return (body) => JSON.parse(solve(body));
  }

  window.fetch = async (url, { body } = {}) => {
    if (url === 'api/sample') return reply(200, sample);
    if (url !== 'api/optimize') return get(url);
    if (key(JSON.parse(body)) === prepared) return reply(200, answer);
    python ??= start();
    try {
      return reply(...(await python)(body));
    } catch (error) {
      python = null;
      say('Python could not be loaded. Check the connection and change something again.');
      throw error;
    }
  };
})();

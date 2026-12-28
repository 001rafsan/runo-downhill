// Opens the packed town away from the page's own thread, so that the menu keeps moving meanwhile.
onmessage = async e => {
  try {
    const { url } = e.data, r = await fetch(url); if (!r.ok) throw new Error('http ' + r.status);
    let got = 0; const count = new TransformStream({ transform(c, k) { got += c.byteLength; postMessage({ got }); k.enqueue(c); } });
    const raw = new Uint8Array(await new Response(r.body.pipeThrough(count).pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    const hl = raw[0] | raw[1] << 8 | raw[2] << 16, head = JSON.parse(new TextDecoder().decode(raw.subarray(4, 4 + hl))); let at = 4 + hl;
    const bytes = (n, w) => { const o = new Uint8Array(n * w); for (let c = 0; c < w; c++) { let s = 0; for (let i = 0, j = c; i < n; i++, j += w) o[j] = s = s + raw[at + i] & 255; at += n; } return o; };
    const wide = (n, w, T, k) => { const o = new T(n * w); for (let c = 0; c < w; c++) { let s = 0; const a = at, b = at + n, d = at + 2 * n, f = at + 3 * n; for (let i = 0, j = c; i < n; i++, j += w) { const z = raw[a + i] | raw[b + i] << 8 | raw[d + i] << 16 | (k > 3 ? raw[f + i] << 24 : 0); s += z >>> 1 ^ -(z & 1); o[j] = s; } at += n * k; } return o; };
    const V = head.v, out = { pos: wide(V, 4, Int16Array, 3), nor: new Int8Array(bytes(V, 4).buffer), uv: wide(V, 2, Uint16Array, 3), tin: bytes(V, 4), l0: bytes(V, 4), idx: wide(head.i, 1, Uint32Array, 4) }, cut = n => raw.slice(at, at += n);
    out.road = cut(head.road[0] * head.road[1] * 18); out.rib = cut(head.rib[0] * head.rib[1]); out.pe = cut(head.crowd.length * 18); out.ps = cut(head.crowd.length * 3);
    postMessage({ head, out }, Object.values(out).map(a => a.buffer));
  } catch (x) { postMessage({ error: String(x?.message || x) }); }
};

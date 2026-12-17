function pilot() {
  "use strict";
  let checks = 0;
  function check(ok, name) {
    if (!ok) throw new Error(name);
    checks++;
  }
  const round = x => Number(x.toFixed(7));
  const rad = a => a * Math.PI / 180;

  // Half-width of channel, insert half-width and half-length (mm).
  // Box bounds on offset (mm), yaw (deg), shrink and growth (mm).
  function geometry([H, w, L], box) {
    function gap([x, a, s, g]) {
      return H - s - Math.abs(x) - (w + g) * Math.abs(Math.cos(rad(a)))
        - L * Math.abs(Math.sin(rad(a)));
    }
    const [dx, yaw, shrink, growth] = box;
    check(yaw >= 0 && yaw < 90 && L * Math.cos(rad(yaw)) >
      (w + growth) * Math.sin(rad(yaw)), "monotone projected extent");
    const singles = box.map((_, i) => gap(box.map((v, j) => i === j ? v : 0)));
    const worst = gap(box);
    for (const x of [-dx, 0, dx]) for (const a of [-yaw, 0, yaw])
      for (const s of [0, shrink]) for (const g of [0, growth]) {
        const corners = [];
        for (const u of [-w - g, w + g]) for (const v of [-L, L])
          corners.push(x + u * Math.cos(rad(a)) - v * Math.sin(rad(a)));
        const direct = H - s - Math.max(...corners.map(Math.abs));
        check(Math.abs(direct - gap([x, a, s, g])) < 1e-10, "corner cross-check");
        check(direct >= worst - 1e-10, "joint bound");
      }
    check(Math.min(...singles) > 0 && worst < 0, "interaction witness");
    return {nominal: gap([0, 0, 0, 0]), single: singles.map(round),
      worst: round(worst), witness: box};
  }

  // Complete reachability over (true engagement, last observation, activity).
  function explore(faults, ideal) {
    const queue = [[false, false, false, []]];
    const seen = new Set();
    let violation = null, progress = false;
    for (let i = 0; i < queue.length; i++) {
      const [e, o, active, trace] = queue[i];
      const key = JSON.stringify([e, o, active]);
      if (seen.has(key)) continue;
      seen.add(key);
      if (active && !e && violation === null) violation = trace;
      if (active && e) progress = true;
      function step(event, truth, observed, nextActive) {
        // Ideal inhibit sees ground truth immediately. Deliberately optimistic.
        queue.push([truth, observed, nextActive && (!ideal || truth), trace.concat(event)]);
      }
      if (active) {
        step("stop", e, false, false);
        if (faults.includes("loss")) step("lose engagement while active", false, o, true);
      } else {
        step("engage", true, o, false);
        step("sample", e, e, false);
        if (o) step("request", e, o, true);
        if (e && faults.includes("slip")) step("slip before request", false, o, false);
        if (faults.includes("bias")) step("shared false indication", e, true, false);
      }
    }
    check(progress, "vacuous refusal");
    return {reachable: seen.size, progress, violation};
  }

  // Solve a small symmetric positive definite system by Cholesky decomposition.
  function solve(A, b) {
    const n = b.length;
    const L = Array.from({length: n}, () => Array(n).fill(0));
    for (let i = 0; i < n; i++) for (let j = 0; j <= i; j++) {
      let v = A[i][j];
      for (let k = 0; k < j; k++) v -= L[i][k] * L[j][k];
      if (i === j && v <= 0) throw new Error("non-positive pivot");
      L[i][j] = i === j ? Math.sqrt(v) : v / L[j][j];
    }
    const x = b.slice();
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < i; j++) x[i] -= L[i][j] * x[j];
      x[i] /= L[i][i];
    }
    for (let i = n - 1; i >= 0; i--) {
      for (let j = i + 1; j < n; j++) x[i] -= L[j][i] * x[j];
      x[i] /= L[i][i];
    }
    return x;
  }

  // Unit distributed load, length and bending rigidity. No chair parameters.
  function beam(n, k) {
    const h = 1 / n, size = 2 * (n + 1);
    const K = Array.from({length: size}, () => Array(size).fill(0));
    const f = Array(size).fill(0);
    const local = [[12, 6*h, -12, 6*h], [6*h, 4*h*h, -6*h, 2*h*h],
      [-12, -6*h, 12, -6*h], [6*h, 2*h*h, -6*h, 4*h*h]];
    const load = [h/2, h*h/12, h/2, -h*h/12];
    for (let p = 0; p < 2*n; p += 2) for (let i = 0; i < 4; i++) {
      f[p+i] += load[i];
      for (let j = 0; j < 4; j++) K[p+i][p+j] += local[i][j] / h**3;
    }
    const first = k === Infinity ? 2 : 1;
    if (first === 1) K[1][1] += k;
    const q = Array(first).fill(0).concat(
      solve(K.slice(first).map(row => row.slice(first)), f.slice(first)));
    const tip = q[size - 2];
    const root = 6 * (q[2] - q[0]) / h**2 - (4*q[1] + 2*q[3]) / h;
    check(Math.abs(tip - (1/8 + 1/(2*k))) < 1e-8, "beam tip");
    check(Math.abs(0.5 - root - 1/(12*n*n)) < 1e-8, "root curvature error");
    return {k: k === Infinity ? "fixed" : k, n, tip: round(tip), root: round(root)};
  }

  const channels = {external: geometry([120, 100, 150], [10, 3, 2, 2]),
    internal: geometry([64, 60, 40], [2, 1, 1, 1])};
  const control = {};
  for (const faults of [[], ["slip"], ["bias"], ["loss"], ["slip", "bias", "loss"]]) {
    const sampled = explore(faults, false), ideal = explore(faults, true);
    const name = faults.join("+") || "nominal";
    const expected = {nominal: 0, slip: 4, bias: 2, loss: 4, "slip+bias+loss": 2};
    check((sampled.violation?.length ?? 0) === expected[name], "shortest witness");
    check(ideal.violation === null, "ideal inhibit");
    control[name] = {sampled, ideal};
  }
  const beams = [Infinity, 40, 4].flatMap(k => [1, 2, 4, 8, 16].map(n => beam(n, k)));
  return {scope: "synthetic only", checks, channels, control, beams};
}

console.log(JSON.stringify(pilot(), null, 2));

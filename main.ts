import fs from "node:fs";
import path from "node:path";

const INF = 1e18;

/** Fast byte-buffer integer scanner for non-negative ASCII integers. */
class IntScanner {
  private readonly buf: Buffer;
  private pos: number;
  private readonly len: number;

  constructor(buf: Buffer) {
    this.buf = buf;
    this.pos = 0;
    this.len = buf.length;
  }

  /** Return next integer, or -1 if end of buffer is reached. */
  nextInt(): number {
    const buf = this.buf;
    const len = this.len;
    let p = this.pos;

    while (p < len && buf[p] <= 32) {
      p++;
    }
    if (p >= len) {
      this.pos = p;
      return -1;
    }

    let val = 0;
    while (p < len && buf[p] > 32) {
      val = val * 10 + (buf[p] - 48);
      p++;
    }
    this.pos = p;
    return val;
  }
}

/** Fixed-capacity binary min-heap storing (distance, node) pairs in typed arrays. */
class MinHeap {
  readonly dist: Float64Array;
  readonly node: Int32Array;
  size: number;

  constructor(capacity: number) {
    this.dist = new Float64Array(capacity);
    this.node = new Int32Array(capacity);
    this.size = 0;
  }

  /** Push a (distance, node) entry onto the heap. */
  push(d: number, u: number): void {
    const hd = this.dist;
    const hn = this.node;
    let idx = this.size++;
    while (idx > 0) {
      const parent = (idx - 1) >> 1;
      if (hd[parent] <= d) break;
      hd[idx] = hd[parent];
      hn[idx] = hn[parent];
      idx = parent;
    }
    hd[idx] = d;
    hn[idx] = u;
  }

  /** Remove the minimum entry after reading dist[0] and node[0]. */
  popRoot(): void {
    const hd = this.dist;
    const hn = this.node;
    const n = --this.size;
    if (n <= 0) return;

    const lastD = hd[n];
    const lastU = hn[n];
    let idx = 0;
    const half = n >> 1;
    while (idx < half) {
      let child = (idx << 1) + 1;
      const right = child + 1;
      if (right < n && hd[right] < hd[child]) {
        child = right;
      }
      if (lastD <= hd[child]) break;
      hd[idx] = hd[child];
      hn[idx] = hn[child];
      idx = child;
    }
    hd[idx] = lastD;
    hn[idx] = lastU;
  }
}

/** Solve all test maps in the input buffer and return formatted output lines. */
function solve(raw: Buffer): string {
  const scanner = new IntScanner(raw);
  const tCases = scanner.nextInt();
  if (tCases < 0) {
    return "";
  }

  const out: string[] = [];

  for (let tc = 0; tc < tCases; tc++) {
    const n = scanner.nextInt();
    const m = scanner.nextInt();
    const s = scanner.nextInt();

    const head = new Int32Array(n).fill(-1);
    const to = new Int32Array(m);
    const wt = new Int32Array(m);
    const next = new Int32Array(m);
    const dist = new Float64Array(n).fill(INF);
    const heap = new MinHeap(m + s + 1);

    for (let i = 0; i < s; i++) {
      const h = scanner.nextInt();
      if (dist[h] !== 0) {
        dist[h] = 0;
        heap.push(0, h);
      }
    }

    for (let i = 0; i < m; i++) {
      const u = scanner.nextInt();
      const v = scanner.nextInt();
      const w = scanner.nextInt();
      to[i] = v;
      wt[i] = w;
      next[i] = head[u];
      head[u] = i;
    }

    let cnt = 0;
    let tot = 0;

    while (heap.size > 0) {
      const d = heap.dist[0];
      const u = heap.node[0];
      heap.popRoot();

      if (d !== dist[u]) {
        continue;
      }
      cnt++;
      tot += d;

      for (let e = head[u]; e !== -1; e = next[e]) {
        const v = to[e];
        const nd = d + wt[e];
        if (nd < dist[v]) {
          dist[v] = nd;
          heap.push(nd, v);
        }
      }
    }

    out.push(`${cnt} ${tot}`);
  }

  return out.join("\n") + "\n";
}

/** Process /input/*.in files to /output/*.out when present, else stdin/stdout. */
function main(): void {
  const inputDir = "/input";
  const outputDir = "/output";

  if (fs.existsSync(inputDir) && fs.statSync(inputDir).isDirectory()) {
    const inFiles = fs
      .readdirSync(inputDir)
      .filter(
        (f) =>
          f.endsWith(".in") &&
          fs.statSync(path.join(inputDir, f)).isFile(),
      )
      .sort();

    if (inFiles.length > 0) {
      fs.mkdirSync(outputDir, { recursive: true });
      for (const fname of inFiles) {
        const inPath = path.join(inputDir, fname);
        const outPath = path.join(outputDir, fname.slice(0, -3) + ".out");
        const raw = fs.readFileSync(inPath);
        fs.writeFileSync(outPath, solve(raw));
      }
      return;
    }
  }

  const raw = fs.readFileSync(0);
  if (raw.length > 0) {
    process.stdout.write(solve(raw));
  }
}

main();

// 交叉驗證：用 Node 跑 index.html 裡的演算法純函式，與 tsp_greedy.py 的輸出逐項比對。
// 用法（在本資料夾）：node verify_with_node.js
const fs = require('fs'), cp = require('child_process');
const html = fs.readFileSync('index.html', 'utf8');
const a = html.indexOf('/* ==== DATA:BEGIN'), b = html.indexOf('/* ==== ALGO:END ==== */');
const L = new Function(html.slice(a, b) + '\nreturn {CONFIG, DATA, allStarts, bruteForce};')();
const py = JSON.parse(cp.execFileSync('python', ['-X', 'utf8', '-I', 'tsp_greedy.py', '--json'], { encoding: 'utf8' }));
const json = JSON.parse(fs.readFileSync('data.json', 'utf8'));
let ok = true; const chk = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) ok = false; };
const eq = (x, y) => JSON.stringify(x) === JSON.stringify(y);
chk(eq(json.matrix, L.DATA.matrix) && eq(json.stations, L.DATA.stations), 'data.json 與 index.html 內嵌資料相同');
chk(json.config.RETURN_TO_START === L.CONFIG.RETURN_TO_START, 'RETURN_TO_START 設定一致');
const A = L.allStarts(L.DATA.matrix), br = L.bruteForce(L.DATA.matrix, 0);
A.runs.forEach((r, s) => chk(eq(r.path, py.runs[s].path) && r.total === py.runs[s].total, `起點 ${s} 路線與總時間一致：${r.path.join('→')}  ${r.total} 分`));
chk(A.best === py.best, `最佳出發站一致：${A.best}`);
chk(eq(br.path, py.brute.path) && br.total === py.brute.total && br.count === py.brute.count, `暴力最佳解一致：${br.path.join('→')}  ${br.total} 分（${br.count} 種）`);
const gaps = A.runs.map(r => (r.total - br.total) / br.total * 100), mx = Math.max(...gaps);
chk(mx >= 10, `陷阱起點存在：起點 ${gaps.indexOf(mx)} 貪婪比最佳多 ${mx.toFixed(1)}%（≥10%）`);
console.log(ok ? '\nALL OK' : '\nFAILED'); process.exit(ok ? 0 : 1);

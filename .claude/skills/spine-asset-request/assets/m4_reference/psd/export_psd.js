// 依 psd_spec.py 產生的 spec.json 寫分層 PSD(ag-psd,不需 canvas)。
// node scripts/psd/export_psd.js <spec.json> <out.psd>
const fs = require('fs');
const { PNG } = require('pngjs');
const { writePsdBuffer } = require('ag-psd');

const [specPath, outPath] = process.argv.slice(2);
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));

function img(file) {
  const p = PNG.sync.read(fs.readFileSync(file));
  // OpenCV 寫的是 BGRA → PNG 本身已是 RGBA 排列,pngjs 讀出即 RGBA
  return { width: p.width, height: p.height, data: new Uint8ClampedArray(p.data.buffer, p.data.byteOffset, p.data.length) };
}

const children = spec.groups.map(g => ({
  name: g.name,
  hidden: !!g.hidden,
  opened: !g.hidden,
  children: g.layers.slice().reverse().map(l => {   // ag-psd 的 children 是由下往上
    const im = img(l.file);
    const layer = { name: l.name, left: l.left, top: l.top, right: l.left + im.width, bottom: l.top + im.height, imageData: im, hidden: !!l.hidden };
    if (l.blend) layer.blendMode = l.blend;
    return layer;
  }),
})).reverse();

const psd = { width: spec.width, height: spec.height, children, imageData: img(spec.composite) };
fs.writeFileSync(outPath, Buffer.from(writePsdBuffer(psd, { generateThumbnail: false, noBackground: true })));
console.log('wrote', outPath, fs.statSync(outPath).size, 'bytes');

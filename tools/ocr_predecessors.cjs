// Single-worker CPU OCR. Each output identifies an entire physical PDF page.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const {createWorker, OEM, PSM} = require('tesseract.js');

async function main() {
  const [images, models, drafts] = process.argv.slice(2).map(p => path.resolve(p));
  if (!drafts) throw Error('Usage: node tools/ocr_predecessors.cjs IMAGE_DIR MODEL_DIR DRAFT_DIR');
  const language = fs.readFileSync(path.join(models, 'hrv.traineddata'));
  const digest = crypto.createHash('sha256').update(language).digest('hex');
  if (digest !== '9e515d9832ce259dbab550b1cc6b998f8b929faf2edacaaca981b05adb130571') {
    throw Error('Unexpected Croatian OCR language model');
  }
  fs.mkdirSync(drafts, {recursive:true});
  const jobs = JSON.parse(fs.readFileSync(path.join(images, 'jobs.json'), 'utf8'));
  const worker = await createWorker('hrv', OEM.LSTM_ONLY, {langPath: models, gzip: false, cacheMethod: 'none'});
  try {
    await worker.setParameters({tessedit_pageseg_mode: PSM.AUTO, user_defined_dpi: '200'});
    for (const [i, job] of jobs.entries()) {
      const file = path.join(drafts, job.image.replace(/\.png$/, '.json'));
      if (fs.existsSync(file)) {
        const old = JSON.parse(fs.readFileSync(file, 'utf8'));
        if (old.pdf_sha256 === job.pdf_sha256 && old.page === job.page && old.id === job.id) continue;
      }
      const {data} = await worker.recognize(path.join(images, job.image));
      const result = {id: job.id, pdf_sha256: job.pdf_sha256, page: job.page,
        ocr_confidence: data.confidence, text: data.text};
      fs.writeFileSync(file + '.tmp', JSON.stringify(result));
      fs.renameSync(file + '.tmp', file);
      if ((i + 1) % 10 === 0) console.log('OCR pages:',i + 1,'/', jobs.length);
    }
  } finally { await worker.terminate(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });

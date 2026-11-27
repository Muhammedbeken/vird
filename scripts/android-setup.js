// Vird: "npx cap add android" sonrasında Android projesini özelleştirir.
// GitHub Actions bunu otomatik çalıştırır; elle çalıştırman gerekmez.
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const app = path.join(root, 'android', 'app');
const res = path.join(app, 'src', 'main', 'res');

function copyDir(src, dst) {
  for (const e of fs.readdirSync(src, { withFileTypes: true })) {
    const s = path.join(src, e.name), d = path.join(dst, e.name);
    if (e.isDirectory()) { fs.mkdirSync(d, { recursive: true }); copyDir(s, d); }
    else fs.copyFileSync(s, d);
  }
}

// 1) Simgeler, açılış ekranı, bildirim simgesi
copyDir(path.join(root, 'resources', 'android', 'res'), res);

// 2) Davet linkleri: vird://davet?t=...
const manPath = path.join(app, 'src', 'main', 'AndroidManifest.xml');
let man = fs.readFileSync(manPath, 'utf8');
if (!man.includes('android:scheme="vird"')) {
  man = man.replace(
    /(<category android:name="android.intent.category.LAUNCHER" \/>\s*<\/intent-filter>)/,
    `$1

            <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="vird" android:host="davet" />
            </intent-filter>`
  );
  if (!man.includes('android:scheme="vird"')) throw new Error('AndroidManifest güncellenemedi');
  fs.writeFileSync(manPath, man);
}

// 2c) Yerel pusula eklentisi (kıble) ve onu kaydeden MainActivity
const javaDir = path.join(app, 'src', 'main', 'java', 'com', 'vird', 'aile');
fs.mkdirSync(javaDir, { recursive: true });
for (const f of fs.readdirSync(path.join(root, 'native', 'android'))) {
  if (f.endsWith('.java')) fs.copyFileSync(path.join(root, 'native', 'android', f), path.join(javaDir, f));
}

// 3) İmza ve sürüm numarası
const run = parseInt(process.env.GITHUB_RUN_NUMBER || '1', 10);
const gPath = path.join(app, 'build.gradle');
let g = fs.readFileSync(gPath, 'utf8');
g = g.replace(/versionCode \d+/, `versionCode ${run}`).replace(/versionName "[^"]*"/, `versionName "1.0.${run}"`);
// Mağaza sürümü: Play yükleme anahtarı GitHub gizli değişkenlerinden gelir (VIRD_KEYSTORE dosya yolu).
// Anahtar yoksa deneme anahtarıyla imzalanır.
const ks = process.env.VIRD_KEYSTORE;
const sign = ks
  ? { file: ks, sp: process.env.VIRD_KEYSTORE_PASS, alias: process.env.VIRD_KEY_ALIAS || 'upload', kp: process.env.VIRD_KEY_PASS || process.env.VIRD_KEYSTORE_PASS }
  : { file: '../../keystore/vird-test.jks', sp: 'virdtest123', alias: 'vird', kp: 'virdtest123' };
if (!g.includes('signingConfigs')) {
  g = g.replace(/(\n\s*buildTypes \{)/, `
    signingConfigs {
        vird {
            storeFile file(${JSON.stringify(sign.file)})
            storePassword ${JSON.stringify(sign.sp)}
            keyAlias ${JSON.stringify(sign.alias)}
            keyPassword ${JSON.stringify(sign.kp)}
        }
    }$1`);
  g = g.replace(/(release \{\s*\n)/, `$1            signingConfig signingConfigs.vird\n`);
  if (!g.includes('signingConfig signingConfigs.vird')) throw new Error('build.gradle güncellenemedi');
}
fs.writeFileSync(gPath, g);

// 4) Uygulamanın kendi sürümünü ve deposunu bilmesi (güncelleme kontrolü, davet linki)
const repo = process.env.GITHUB_REPOSITORY || '';
const store = process.env.VIRD_STORE === '1';
fs.writeFileSync(path.join(root, 'www', 'js', 'build.js'),
  `window.VIRD_BUILD=${run};window.VIRD_REPO=${JSON.stringify(repo)};window.VIRD_STORE=${store};\n`);

console.log('Vird Android ayarları tamam. Sürüm 1.0.' + run + (repo ? ' / ' + repo : '') + (store ? ' / mağaza sürümü' : '') + (ks ? ' / yükleme anahtarı' : ' / deneme anahtarı'));

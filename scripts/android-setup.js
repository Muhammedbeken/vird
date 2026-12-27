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
// İmza: anahtar dosyası ve şifreler sadece GitHub gizli değişkenlerinden gelir; repoda anahtar ya da şifre tutulmaz.
// Şifreler build.gradle'a yazılmaz, Gradle derleme sırasında ortam değişkeninden okur.
const ks = process.env.VIRD_KEYSTORE;
if (!ks) throw new Error('VIRD_KEYSTORE tanımlı değil. İmza anahtarını GitHub Secrets\'a ekle (KURULUM.md > İmza anahtarı).');
if (!g.includes('signingConfigs')) {
  g = g.replace(/(\n\s*buildTypes \{)/, `
    signingConfigs {
        vird {
            storeFile file(System.getenv("VIRD_KEYSTORE"))
            storePassword System.getenv("VIRD_KEYSTORE_PASS")
            keyAlias(System.getenv("VIRD_KEY_ALIAS") ?: "upload")
            keyPassword(System.getenv("VIRD_KEY_PASS") ?: System.getenv("VIRD_KEYSTORE_PASS"))
        }
    }$1`);
  g = g.replace(/(release \{\s*\n)/, `$1            signingConfig signingConfigs.vird\n`);
  if (!g.includes('signingConfig signingConfigs.vird')) throw new Error('build.gradle güncellenemedi');
}
fs.writeFileSync(gPath, g);

// 4) Uygulamanın kendi sürümünü ve deposunu bilmesi (güncelleme kontrolü, davet linki)
const repo = process.env.GITHUB_REPOSITORY || '';
const store = process.env.VIRD_STORE === '1';
// Diyanet'in yazılı izni gelene kadar Play paketi mushafsız ve mealsiz çıkar: veri dosyaları pakete hiç girmez.
const kuransiz = process.env.VIRD_KURANSIZ === '1';
if (kuransiz) for (const f of ['meal', 'mushaf', 'ayah', 'kelime']) fs.rmSync(path.join(root, 'www', 'data', f + '.json'), { force: true });
fs.writeFileSync(path.join(root, 'www', 'js', 'build.js'),
  `window.VIRD_BUILD=${run};window.VIRD_REPO=${JSON.stringify(repo)};window.VIRD_STORE=${store};window.VIRD_KURANSIZ=${kuransiz};window.VIRD_YENI_ANAHTAR=${store || process.env.VIRD_YENI_ANAHTAR === '1'};\n`);

console.log('Vird Android ayarları tamam. Sürüm 1.0.' + run + (repo ? ' / ' + repo : '') + (store ? ' / mağaza sürümü' : '') + (kuransiz ? ' / mushafsız' : '') + ' / imza: ' + path.basename(ks));

# Vird Android: kurulum ve güncelleme

## İlk kurulum (bir kez, bilgisayardan)

### 1. Firebase
1. **console.firebase.google.com** → projeni aç (`vird-aile-b4a3d`).
2. **Authentication → Oturum açma yöntemi → Anonim**: etkin olmalı.
3. **Firestore Database → Kurallar**: içindekileri sil, `firestore.rules` dosyasının içeriğini yapıştır → **Yayınla**.
   Kurallar dosyası her değiştiğinde bu adımı tekrarla.
4. Firebase ayarları `www/js/firebase-config.js` dosyasında zaten hazır.

### 2. İmza anahtarı (bir kez)
Repoda imza anahtarı ya da şifre tutulmaz. GitHub sürümü (APK) için bir anahtar oluşturup GitHub'a gizli değişken olarak ekle:
```bash
keytool -genkeypair -v -keystore vird-apk.jks -alias vird -keyalg RSA -keysize 2048 -validity 10000
base64 -w0 vird-apk.jks > vird-apk.b64
```
GitHub → **Settings → Secrets and variables → Actions → New repository secret**:
- `VIRD_APK_KEYSTORE`: `vird-apk.b64` dosyasının içeriği
- `VIRD_APK_PASSWORD`: anahtar şifresi
- (isteğe bağlı) `VIRD_APK_ALIAS`: `vird` dışında bir ad verdiysen

Play paketi için ayrı bir yükleme anahtarı: `VIRD_UPLOAD_KEYSTORE`, `VIRD_UPLOAD_PASSWORD` (alias `upload`).
`.jks` dosyasını ve şifreyi güvenli bir yerde sakla, repoya koyma. Anahtar kaybolursa telefonlardaki uygulama güncellenemez.

### 3. GitHub
1. `vird` reposuna bu klasördeki her şeyi yükle (Add file → Upload files).
   `.github/workflows/android.yml` repoda olmalı; yoksa Actions → New workflow → set up a workflow yourself ile oluştur.
2. **Settings → Pages** → Branch `main`, klasör `/docs` → Save (davet sayfası).
3. **Actions** sekmesinde "Android APK" yeşil tik alınca APK hazırdır.

### 4. Telefon
1. `https://github.com/KULLANICI/vird/releases/latest/download/vird.apk` adresini telefonda aç, indir, kur.
2. Vird'i aç → adını yaz → **Başla** → bildirim iznine izin ver.
3. **Gruplar** sekmesi → grup oluştur (Aile, Arkadaşlar ya da özel ad) → **Davet linki gönder**.
4. Davet edilen kişi linke dokunur → uygulamayı indirir → **Vird'de aç** → adını yazıp katılır.
5. **Ayarlar → Namaz vakitleri**: il/ilçe seç; vakitlerden kaç dakika önce bildirim geleceğini seç.

## Güncelleme
1. Kurallar dosyası değiştiyse önce Firebase'de **Yayınla** (yukarıda 1.3).
2. Değişen dosyaları GitHub'da aynı klasörlerine yükle → Commit.
3. APK otomatik derlenir; uygulamada **"Yeni sürüm hazır"** çıkar → indir, eskisinin üstüne kur. Veriler korunur.

## Bilmen gerekenler
- **Gruplar:** İstediğin kadar grubun olabilir. Kişisel görevlerin tek listedir ve bütün gruplarında aynı kalır; her grubun ayrıca kendi ortak görevleri vardır.
- **Telefon değişirse:** Eski telefonda Ayarlar → Grup → **Yeni telefona taşı** linkini üret, yeni telefonda aç. Eski telefon elinde değilse grup sahibi senin için **Telefon değişti** linki üretir. Linkler 24 saat geçerlidir ve tek kullanımlıktır; genel davet linkiyle başkasının kaydı sahiplenilemez.
- **Telefonsuz üye telefon alırsa:** Ayarlar → Grup → **Telefonuna bağla** linkini o kişiye gönder.
- **Davetler** 7 gün geçerlidir. Gruptan ayrılan ya da grup sahibinin çıkardığı kişi grubu artık göremez.
- **Bildirimler** telefonun kendisi tarafından zamanlanır. Namaz vakti ve oruç hatırlatmaları önümüzdeki 21 gün için kurulur ve uygulama her açıldığında yenilenir; uygulamayı üç haftadan uzun açmazsan bu hatırlatmalar durur.
- **Namaz vakitleri:** İl/ilçe seçiminde vakitler Diyanet İşleri Başkanlığı'nın yayımladığı vakitlerden gelir (açık bir aracı servis üzerinden). Servise ulaşılamazsa Diyanet ölçüleriyle telefonda hesaplanır.
- **Bildirim izni (Android 12+):** "Alarmlar ve hatırlatıcılar" izni verilmezse hatırlatmalar birkaç dakika gecikebilir; Ayarlar → Bildirimler'den izin verilebilir.
- **Günün hadisi:** Uygulamaya eklenmiş, kaynakları belirtilmiş tanınmış hadislerden seçilir; metinler kısa ve sadeleştirilmiş meal şeklindedir.
- **Verilerimi sil** (Ayarlar): kayıtlarını, grup üyeliklerini ve telefonun bağlantısını kalıcı olarak siler.
- **Yeni imza anahtarına geçiş:** `VIRD_APK_KEYSTORE` ve `VIRD_APK_PASSWORD` eklenene kadar APK eski deneme anahtarıyla (`keystore/vird-test.jks`) imzalanır. Eklendikten sonraki ilk derleme yeni anahtarla imzalanır ve eski APK'nın üstüne kurulamaz. 1.0.29 bunu fark edip kullanıcıya önce taşıma linki hazırlatır; bu yüzden **önce herkes 1.0.29'a geçmeli**. Geçiş bitince `keystore/` klasörü silinebilir.

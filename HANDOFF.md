# HANDOFF — temsor-apify + basit gelir planı (2026-12-14)

## Hedef
Kendi kendine günde $10-20 getiren iki kanal (plan: `/home/hermes/fikir/70-basit-gelir-2026-12.md`):
1. Etsy'de hazır nakış dosyası kataloğu (ana gelir).
2. Apify Store'da nakış aktörleri (ikincil kanal).

## Bitenler
- Apify hesabı: Google ile giriş yapıldı, kullanıcı adı `temsor`, profil herkese açık (ad "Temsor", bio, README).
  Token: `/home/hermes/sir/apify-token` (adı "temsor-cli", **2027-03-15'te sona eriyor**). Hesap FREE plan.
- Stitch API anahtarı `apify-actor` oluşturuldu (temsor-stitch konteyneri `apikeys.create`, aylık 20000, saatte 300):
  `/home/hermes/sir/stitch-apify-key`.
- Aktör `temsor/embroidery-digitizer` (id `YgGLoYuosHHefFIMn`): build SUCCEEDED, bulutta gerçek çalıştırma OK
  (90 mm, 11.738 dikiş, 5 renk; DST/PES/önizleme linkleri). Durum: **Private**.
  Kod: `embroidery-digitizer/` (Python, apify 4.3.0, httpx). stitchmylogo.com `/v1/digitize` çağırıyor,
  başarılı her tasarım için `design-digitized` olayını ücretlendiriyor.
- Yükleme: `python3 /tmp/trb/push.py [aktör_dizini]` (API ile kaynak dosyaları + gizli env + build).
  `/tmp` silinmiş olabilir; betik kısa, gerekirse yeniden yazılır. **apify-cli kullanma, etkileşimli soruda takılıyor.**
- Repo: github.com/temsor-admin/temsor-apify (public), örnek görsel `samples/logo.png`.

## Kalanlar (sırayla)
1. ✅ (12-14) Ödeme/fatura bilgisi girildi (Different method, Yapı Kredi IBAN, SWIFT YAPITRISXXX; doğrulama ≤5 iş günü).
   PPE aktif: `design-digitized` $0,40 (flat), Actor Start $0,00005. Output schema eklendi (build y2rfVyOBaXPE52EEG OK).
2. ✅ (12-14) Serdar yayınladı: https://apify.com/temsor/embroidery-digitizer (isPublic, kategoriler AUTOMATION/ECOMMERCE/DEVELOPER_TOOLS).
   Store listesi otomatik kontrolden sonra (≤3 gün). Yayın onayı (şart kabulü) Serdar'ın işi — sınıflandırıcı engelliyor.
3. ✅ (12-14) Aktör 2 `temsor/embroidery-file-inspector` (id `D0HRIBdjg77UsgGk1`): pyembroidery, 41 okuma formatı,
   ölçü/dikiş/atlama/kesme/renk/süre, PNG önizleme, 8 formata dönüşüm. Bulut testi OK (DST+PES 11.521 dikiş; .md ücretsiz hata).
   PPE `file-inspected` $0,05 aktif, kategoriler ayarlı. **Serdar yayınlayacak:**
   https://console.apify.com/actors/D0HRIBdjg77UsgGk1/publication → Publish Actor → şart kutusu → Confirm to publish.
4. Etsy: dükkânı **Serdar telefondan** açacak (TR IP; kimlik + selfie Persona; açılış ücreti telefondan ödenir).
   Sunucu FR IP olduğu için dükkânı tarayıcıdan açmadık, askı riski var. Dükkân açılınca Etsy API anahtarı alınır.
5. Etsy katalog hattı: tema → çizim → digitize → kalite kapısı → 5 format → mockup → ilan metni → taslak.
   İlk 50 ilan, 5-10 desenlik setler $5,99-12,99. Marka/karakter deseni YOK.
6. Haftalık Apify boşluk tarayıcısı: store API `https://api.apify.com/v2/store?limit=1000&offset=N&sortBy=popularity`.
   Kriter: 30 günlük kullanıcı ≥300 ve lider aktörün puanı <3,8.

## Doğrulama
- `curl -s -H "Authorization: Bearer $(cat ~/sir/apify-token)" https://api.apify.com/v2/users/me` → username temsor.
- Bulut çalıştırma: POST `/v2/acts/YgGLoYuosHHefFIMn/runs?waitForFinish=240` ve body
  `{"imageUrls":["https://raw.githubusercontent.com/temsor-admin/temsor-apify/main/samples/logo.png"]}`
  → SUCCEEDED, status ok.

## Tuzaklar
- Kalıcı tarayıcı (CDP 9333) Apify konsolunda kilitlendi (load 10). Çözüm: `sudo systemctl restart temsor-tarayici`.
  İş bitince fazla sekmeleri kapat. Script'te `browser.close()` çağırma, sadece `process.exit`.
- Apify react-select alanlarına tıklama yerine focus + klavye kullan.
- Profil kaydında README boşsa "Skip editing README?" diyaloğu çıkıyor, README'yi doldur.

## Yeni oturum için ilk istem
Read HANDOFF.md and continue from Remaining. Serdar'ın adres ve IBAN bilgisi geldiyse Apify ödeme formunu doldur,
PPE fiyatını $0,40 `design-digitized` olarak ayarla ve aktörü yayınla. Sonra aktör 2'yi (inspector) yaz ve
Etsy katalog hattına başla.

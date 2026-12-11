# Bulut Oyun Platformu

**Ekip:** 13 – Hayati / Efe

| Üye | GitHub | Modül |
|---|---|---|
| Hayati Alpay Çam | hayati3806 | Modül 1 – Oyun Katalog (app/modules/module_1) |
| Efe Can Ürper | Efcardew | Modül 2 – Oturum Yönetimi (app/modules/module_2) |

Nesne Yönelimli Programlama dersi için hazırlanmış bir takım projesi. Oyuncuların oyunları bulut sunucularda oynadığı bir platform düşünülmüş ve bunun sınıfları Python ile yazılmış.

## Nasıl çalıştırılır

Ekstra bir şey kurmaya gerek yok, Python 3.8 veya üzeri yüklü olması yeterli. Sadece Python'un kendi kütüphaneleri kullanılıyor.


```
python main.py
```

Menü açılıyor, oradan modül seçince o modülün demosu çalışıyor.

Menüde 3 seçilince iki modülün birlikte çalıştığı entegrasyon senaryosu çalışıyor.

Demoları tek başına çalıştırmak için:

```
python -m app.modules.module_1.demo
python -m app.modules.module_2.demo
```

Testleri çalıştırmak için:


```
python -m unittest discover tests
```

## Modüller

- module_1: Katalog
- module_2: Oturum yönetimi

## Modül 1 - Oyun Katalog

Bu modül Hayati Alpay Çam tarafından yazıldı. Platformdaki oyunların listesini yönetiyor: oyun ekleme, güncelleme, yayına alma, bakıma alma, kaldırma, türe ve duruma göre listeleme, başlıkta arama, en çok oynanan ve en yüksek puanlı oyun raporları, kataloğu JSON dosyasına kaydetme ve yükleme.

GameBase diye soyut bir sınıf var, oyun türleri bundan türetildi:

- SinglePlayerGame: bölüm sayısı var
- MultiplayerGame: en fazla oyuncu sayısı var
- VirtualRealityGame: gerekli VR gözlüğü var

Hepsinde tanit(), oyun_turu(), gereken_bant_genisligi() ve tahmini_oturum_suresi() metotları var ama her sınıf bunları kendine göre yazıyor.

Oyun ilk eklenince durumu draft oluyor, yayına alınınca published oluyor. Published iken bakıma alınabiliyor (maintenance), bakımdan tekrar yayına dönebiliyor. Her durumdan removed'a geçilebiliyor, kaldırılan oyun tekrar yayına alınamıyor.

OyunDeposu oyunları tutuyor: ekleme, silme, id ile bulma, türe, duruma ve pakete göre filtreleme. KatalogServisi asıl işleri yapıyor. Oturum modülü oturum başlatmadan önce KatalogServisi.yayinda_mi() ile oyunun yayında olup olmadığını soruyor, oturum bitince KatalogServisi.oynanma_kaydet() ile oynanma sayısını artırıyor.

Hata sınıfları: KatalogHatasi, GecersizOyunVerisiHatasi, GecersizDurumHatasi, OyunBulunamadiHatasi, TekrarlananOyunHatasi.

Testler tests/test_module_1.py dosyasında.

## Modül 2 - Oturum Yönetimi

Bu modül Efe Can Ürper tarafından yazıldı. Bir oyuncu oyun açınca bir oturum oluşuyor, bu modül de o oturumu yönetiyor. Oturumu başlatma, duraklatma, devam ettirme, bitirme ve oturumun maliyetini hesaplama gibi şeyler burada.

GameSessionBase diye soyut bir sınıf var, diğer oturum türleri bundan türetildi:

- StandardSession: çözünürlük seçilebiliyor (480p, 720p, 1080p)
- HighQualitySession: bit hızı var, bit hızı arttıkça fiyat da artıyor
- LowLatencySession: gecikme hedefi var, gecikme düştükçe ek ücret alınıyor
- MobileSession: telefondan oynanan oturum, mobil veriyle oynanırsa biraz daha pahalı oluyor

Hepsinde maliyet_hesapla() ve tanit() metotları var ama her sınıf bunları kendine göre yazıyor.

Oturum ilk oluşunca durumu queued oluyor, başlatınca running oluyor. Running iken duraklatılabiliyor (paused), paused iken de tekrar devam ettirilebiliyor. İkisinden de finished'a geçilebiliyor. Bitmiş bir oturumu tekrar başlatmaya çalışınca hata veriyor.

Oturum 60 dakikayı geçerse sonraki her başlamış saat için 0.5 TL ekstra ücret ekleniyor.

OturumDeposu oturumları tutuyor. Ekleme, silme, id ile bulma, oyuncuya göre ve duruma göre filtreleme yapılabiliyor.

OturumServisi asıl işleri yapan sınıf. Oturum başlatırken Katalog modülüne oyunun yayında olup olmadığını soruyor, yayında değilse oturumu başlatmıyor. Oturum bitince de Katalog'a oyunun oynandığını bildiriyor. Bunun dışında oyuncunun eski oturumlarını ve aynı anda kaç oturum açık olduğunu da gösterebiliyor.

Hatalar için modüle özel sınıflar yazıldı: OturumHatasi, GecersizOturumVerisiHatasi, GecersizOturumDurumuHatasi ve EsZamanliOturumHatasi.

Testler tests/test_module_2.py dosyasında.

## Kim neyi yazdı

- **Hayati Alpay Çam (module_1):** base.py (GameBase ve hata sınıfları), implementations.py (SinglePlayerGame, MultiplayerGame, VirtualRealityGame, KatalogServisi), repository.py (OyunDeposu), demo.py, __init__.py, tests/test_module_1.py. main.py içinde: Katalog demosunun menüden açılması düzeltmesi, menüye entegrasyon seçeneği, entegrasyon senaryosunun 1. ve 5. adımları.
- **Efe Can Ürper (module_2):** base.py (GameSessionBase ve hata sınıfları), implementations.py (StandardSession, HighQualitySession, LowLatencySession, MobileSession, OturumServisi), repository.py (OturumDeposu), demo.py, __init__.py, tests/test_module_2.py. main.py içinde: menü yapısı ve entegrasyon senaryosunun 2–4. adımları.
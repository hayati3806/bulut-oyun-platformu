# Bulut Oyun Platformu

Nesne Yönelimli Programlama dersi için yaptığımız takım projesi. Oyuncuların oyunları bulut sunucularda oynadığı bir platform düşündük ve bunun sınıflarını Python ile yazdık.

## Nasıl çalıştırılır

Ekstra bir şey kurmaya gerek yok, Python 3 yüklü olması yeterli.


python main.py


Menü açılıyor, oradan modül seçince o modülün demosu çalışıyor.

Testleri çalıştırmak için:


python -m unittest discover tests


## Modüller

- module_1: Katalog
- module_2: Oturum yönetimi

## Modül 2 - Oturum Yönetimi

Bu modülü ben yaptım. Bir oyuncu oyun açınca bir oturum oluşuyor, bu modül de o oturumu yönetiyor. Oturumu başlatma, duraklatma, devam ettirme, bitirme ve oturumun maliyetini hesaplama gibi şeyler burada.

GameSessionBase diye soyut bir sınıf yazdım, diğer oturum türlerini bundan türettim:

- StandardSession: çözünürlük seçilebiliyor (480p, 720p, 1080p)
- HighQualitySession: bit hızı var, bit hızı arttıkça fiyat da artıyor
- LowLatencySession: gecikme hedefi var, gecikme düştükçe ek ücret alınıyor
- MobileSession: telefondan oynanan oturum, mobil veriyle oynanırsa biraz daha pahalı oluyor

Hepsinde maliyet_hesapla() ve tanit() metotları var ama her sınıf bunları kendine göre yazıyor.

Oturum ilk oluşunca durumu queued oluyor, başlatınca running oluyor. Running iken duraklatılabiliyor (paused), paused iken de tekrar devam ettirilebiliyor. İkisinden de finished'a geçilebiliyor. Bitmiş bir oturumu tekrar başlatmaya çalışınca hata veriyor.

Oturum 60 dakikayı geçerse her ek saat için 0.5 TL ekstra ücret ekleniyor.

OturumDeposu oturumları tutuyor. Ekleme, silme, id ile bulma, oyuncuya göre ve duruma göre filtreleme yapılabiliyor.

OturumServisi asıl işleri yapan sınıf. Oturum başlatırken Katalog modülüne oyunun yayında olup olmadığını soruyor, yayında değilse oturumu başlatmıyor. Oturum bitince de Katalog'a oyunun oynandığını bildiriyor. Bunun dışında oyuncunun eski oturumlarını ve aynı anda kaç oturum açık olduğunu da gösterebiliyor.

Hatalar için kendi sınıflarımızı yazdık: OturumHatasi, GecersizOturumVerisiHatasi, GecersizOturumDurumuHatasi ve EsZamanliOturumHatasi.

Testler tests/test_module_2.py dosyasında.

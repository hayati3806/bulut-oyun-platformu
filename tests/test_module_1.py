import json
import os
import tempfile
import unittest

from app.modules.module_1 import (
    GameBase, SinglePlayerGame, MultiplayerGame, VirtualRealityGame,
    KatalogServisi, OyunDeposu,
    GecersizOyunVerisiHatasi, GecersizDurumHatasi, OyunBulunamadiHatasi, TekrarlananOyunHatasi,
)


# Testlerde kullanılacak örnek oyunları oluşturan yardımcı fonksiyon
def ornek_oyunlar_olustur():
    return [
        SinglePlayerGame(1, "Space Race", "aksiyon", "basic", 12),
        MultiplayerGame(2, "Arena Clash", "aksiyon", "premium", 64),
        VirtualRealityGame(3, "Deep Ocean VR", "macera", "family", "Meta Quest 3"),
    ]


# Oyun nesnelerinin doğru oluşturulmasını test eder
class TestOyunOlusturma(unittest.TestCase):

    # Tek oyunculu oyunun alanlarının doğru atandığını kontrol eder
    def test_tek_oyunculu_alanlar(self):
        oyun = SinglePlayerGame(1, "  Space Race ", "Aksiyon", "basic", 12)
        self.assertEqual(oyun.game_id, 1)
        self.assertEqual(oyun.title, "Space Race")
        self.assertEqual(oyun.genre, "aksiyon")
        self.assertEqual(oyun.bolum_sayisi, 12)

    # Yeni oyunun taslak durumda ve sıfır oynanmayla başladığını kontrol eder
    def test_yeni_oyun_varsayilanlari(self):
        oyun = MultiplayerGame(2, "Arena", "spor", "premium", 10)
        self.assertEqual(oyun.status, "draft")
        self.assertEqual(oyun.play_count, 0)

    # VR oyununun gözlük bilgisini sakladığını kontrol eder
    def test_vr_gozluk(self):
        oyun = VirtualRealityGame(3, "Deep Ocean", "macera", "family", "Meta Quest 3")
        self.assertEqual(oyun.gerekli_gozluk, "Meta Quest 3")
        self.assertTrue(oyun.uyumlu_mu("meta quest 3"))
        self.assertFalse(oyun.uyumlu_mu("Valve Index"))

    # Soyut sınıftan doğrudan nesne oluşturulamadığını kontrol eder
    def test_temel_sinif_soyut(self):
        with self.assertRaises(TypeError):
            GameBase(1, "Test", "aksiyon", "basic")

    # Oluşturulan oyun sayısının sınıf metoduyla arttığını kontrol eder
    def test_olusturulan_sayisi_artar(self):
        onceki = GameBase.olusturulan_sayisi()
        ornek_oyunlar_olustur()
        self.assertEqual(GameBase.olusturulan_sayisi(), onceki + 3)

    # Her alt sınıfın kendi tür adını döndürdüğünü kontrol eder (çok biçimlilik)
    def test_oyun_turu_cok_bicimlilik(self):
        turler = [oyun.oyun_turu() for oyun in ornek_oyunlar_olustur()]
        self.assertEqual(turler, ["Tek oyunculu", "Çok oyunculu", "Sanal gerçeklik"])

    # Her alt sınıfın farklı bant genişliği hesapladığını kontrol eder (çok biçimlilik)
    def test_bant_genisligi_cok_bicimlilik(self):
        tek, coklu, vr = ornek_oyunlar_olustur()
        self.assertEqual(tek.gereken_bant_genisligi(), 15)
        self.assertEqual(coklu.gereken_bant_genisligi(), 26)
        self.assertEqual(vr.gereken_bant_genisligi(), 50)

    # tanit() metodunun alt sınıfa özgü bilgiyi içerdiğini kontrol eder
    def test_tanitim_ozel_bilgi_icerir(self):
        tek, coklu, vr = ornek_oyunlar_olustur()
        self.assertIn("12 bölümlük", tek.tanit())
        self.assertIn("64 kişilik", coklu.tanit())
        self.assertIn("Meta Quest 3", vr.tanit())

    # sozluge_cevir ve sozlukten_olustur ile oyunun aynen geri oluşturulduğunu kontrol eder
    def test_sozluge_cevir_ve_geri_olustur(self):
        oyun = MultiplayerGame(5, "Arena", "spor", "basic", 8)
        oyun.yayinla()
        kopya = MultiplayerGame.sozlukten_olustur(oyun.sozluge_cevir())
        self.assertEqual(kopya.title, "Arena")
        self.assertEqual(kopya.en_fazla_oyuncu, 8)
        self.assertEqual(kopya.status, "published")

    # Tek oyunculu oyunda ilerleme yüzdesinin doğru hesaplandığını kontrol eder
    def test_ilerleme_yuzdesi(self):
        oyun = SinglePlayerGame(1, "Story", "macera", "basic", 4)
        self.assertEqual(oyun.ilerleme_yuzdesi(1), 25.0)
        self.assertEqual(oyun.ilerleme_yuzdesi(4), 100.0)

    # Çok oyunculu oyunda oda kapasitesinin doğru kontrol edildiğini test eder
    def test_yer_var_mi(self):
        oyun = MultiplayerGame(2, "Arena", "spor", "basic", 4)
        self.assertTrue(oyun.yer_var_mi(3))
        self.assertFalse(oyun.yer_var_mi(4))


# Geçersiz girişlerde doğru hataların fırlatıldığını test eder
class TestDogrulama(unittest.TestCase):

    # Boş başlığın kabul edilmediğini kontrol eder
    def test_bos_baslik(self):
        with self.assertRaises(GecersizOyunVerisiHatasi):
            SinglePlayerGame(1, "   ", "aksiyon", "basic", 5)

    # Boş türün kabul edilmediğini kontrol eder
    def test_bos_tur(self):
        with self.assertRaises(GecersizOyunVerisiHatasi):
            SinglePlayerGame(1, "Oyun", "", "basic", 5)

    # Pozitif olmayan ya da sayı olmayan ID'nin kabul edilmediğini kontrol eder
    def test_gecersiz_id(self):
        for hatali_id in (0, -3, "1", 2.5, True):
            with self.assertRaises(GecersizOyunVerisiHatasi):
                SinglePlayerGame(hatali_id, "Oyun", "aksiyon", "basic", 5)

    # Tanımsız paket adının kabul edilmediğini kontrol eder
    def test_gecersiz_paket(self):
        with self.assertRaises(GecersizOyunVerisiHatasi):
            SinglePlayerGame(1, "Oyun", "aksiyon", "gold", 5)

    # Bölüm sayısının sınırlar dışında olamayacağını kontrol eder
    def test_gecersiz_bolum_sayisi(self):
        with self.assertRaises(GecersizOyunVerisiHatasi):
            SinglePlayerGame(1, "Oyun", "aksiyon", "basic", 0)
        with self.assertRaises(GecersizOyunVerisiHatasi):
            SinglePlayerGame(1, "Oyun", "aksiyon", "basic", 501)

    # Oyuncu sayısının sınırlar dışında olamayacağını kontrol eder
    def test_gecersiz_oyuncu_sayisi(self):
        with self.assertRaises(GecersizOyunVerisiHatasi):
            MultiplayerGame(1, "Oyun", "spor", "basic", 1)
        with self.assertRaises(GecersizOyunVerisiHatasi):
            MultiplayerGame(1, "Oyun", "spor", "basic", 1001)

    # Boş gözlük adının kabul edilmediğini kontrol eder
    def test_gecersiz_gozluk(self):
        with self.assertRaises(GecersizOyunVerisiHatasi):
            VirtualRealityGame(1, "Oyun", "macera", "basic", " ")

    # Setter'ın sonradan yapılan hatalı atamayı da engellediğini kontrol eder
    def test_setter_sonraki_degisikligi_engeller(self):
        oyun = SinglePlayerGame(1, "Oyun", "aksiyon", "basic", 5)
        with self.assertRaises(GecersizOyunVerisiHatasi):
            oyun.title = ""
        self.assertEqual(oyun.title, "Oyun")

    # Oyunda olmayan bölüm için ilerleme hesaplanamadığını kontrol eder
    def test_ilerleme_aralik_disi(self):
        oyun = SinglePlayerGame(1, "Oyun", "aksiyon", "basic", 3)
        with self.assertRaises(GecersizOyunVerisiHatasi):
            oyun.ilerleme_yuzdesi(4)

    # Sözlükte geçersiz durum varsa oyun oluşturulmadığını kontrol eder
    def test_sozlukte_gecersiz_durum(self):
        veri = {"game_id": 1, "title": "Oyun", "genre": "aksiyon", "min_tier": "basic", "bolum_sayisi": 3, "status": "x"}
        with self.assertRaises(GecersizOyunVerisiHatasi):
            SinglePlayerGame.sozlukten_olustur(veri)


# Oyun durumları arasındaki geçişleri test eder
class TestDurumGecisleri(unittest.TestCase):

    # Her testten önce taslak durumda yeni bir oyun hazırlar
    def setUp(self):
        self.oyun = SinglePlayerGame(1, "Space Race", "aksiyon", "basic", 10)

    # Taslaktan yayına geçişi kontrol eder
    def test_taslaktan_yayina(self):
        self.oyun.yayinla()
        self.assertEqual(self.oyun.status, "published")
        self.assertTrue(self.oyun.oynanabilir_mi())

    # Yayından bakıma ve tekrar yayına geçişi kontrol eder
    def test_bakim_dongusu(self):
        self.oyun.yayinla()
        self.oyun.bakima_al()
        self.assertEqual(self.oyun.status, "maintenance")
        self.assertFalse(self.oyun.oynanabilir_mi())
        self.oyun.yayinla()
        self.assertEqual(self.oyun.status, "published")

    # Taslaktaki oyunun bakıma alınamadığını kontrol eder
    def test_taslak_bakima_alinamaz(self):
        with self.assertRaises(GecersizDurumHatasi):
            self.oyun.bakima_al()

    # Kaldırılmış oyunun hiçbir duruma geçemediğini kontrol eder
    def test_kaldirilan_oyun_son_durum(self):
        self.oyun.kaldir()
        with self.assertRaises(GecersizDurumHatasi):
            self.oyun.yayinla()
        with self.assertRaises(GecersizDurumHatasi):
            self.oyun.bakima_al()
        self.assertEqual(self.oyun.status, "removed")

    # Yayındaki oyunun tekrar yayına alınamadığını kontrol eder
    def test_iki_kez_yayinlama(self):
        self.oyun.yayinla()
        with self.assertRaises(GecersizDurumHatasi):
            self.oyun.yayinla()

    # Durumun dışarıdan doğrudan değiştirilemediğini kontrol eder
    def test_durum_salt_okunur(self):
        with self.assertRaises(AttributeError):
            self.oyun.status = "published"

    # Sadece yayındaki oyunun oynanma sayısının arttığını kontrol eder
    def test_oynanma_sadece_yayindayken(self):
        with self.assertRaises(GecersizDurumHatasi):
            self.oyun.oynanma_sayisini_artir()
        self.oyun.yayinla()
        self.oyun.oynanma_sayisini_artir()
        self.oyun.oynanma_sayisini_artir()
        self.assertEqual(self.oyun.play_count, 2)


# Oyun deposunun ekleme, silme, bulma ve filtreleme işlemlerini test eder
class TestOyunDeposu(unittest.TestCase):

    # Her testten önce üç oyun içeren bir depo hazırlar
    def setUp(self):
        self.depo = OyunDeposu()
        for oyun in ornek_oyunlar_olustur():
            self.depo.ekle(oyun)

    # Eklenen oyunların sayısını ve varlığını kontrol eder
    def test_ekleme_ve_uzunluk(self):
        self.assertEqual(len(self.depo), 3)
        self.assertIn(2, self.depo)
        self.assertTrue(self.depo.var_mi(3))

    # Aynı ID ile ikinci oyun eklenemediğini kontrol eder
    def test_tekrarlanan_id(self):
        with self.assertRaises(TekrarlananOyunHatasi):
            self.depo.ekle(SinglePlayerGame(1, "Kopya", "aksiyon", "basic", 2))

    # Oyun olmayan nesnenin eklenemediğini kontrol eder
    def test_yanlis_tur_eklenemez(self):
        with self.assertRaises(TypeError):
            self.depo.ekle("oyun değil")

    # ID ile oyun bulmayı kontrol eder
    def test_id_ile_bul(self):
        self.assertEqual(self.depo.id_ile_bul(2).title, "Arena Clash")

    # Olmayan ID arandığında hata fırlatıldığını kontrol eder
    def test_olmayan_oyunu_bul(self):
        with self.assertRaises(OyunBulunamadiHatasi):
            self.depo.id_ile_bul(99)

    # Silme işleminin oyunu depodan çıkardığını kontrol eder
    def test_sil(self):
        removed = self.depo.sil(1)
        self.assertEqual(removed.title, "Space Race")
        self.assertNotIn(1, self.depo)
        with self.assertRaises(OyunBulunamadiHatasi):
            self.depo.sil(1)

    # Türe göre filtrelemenin büyük-küçük harf duyarsız çalıştığını kontrol eder
    def test_ture_gore_filtrele(self):
        sonuc = self.depo.ture_gore_filtrele("Aksiyon")
        self.assertEqual({oyun.game_id for oyun in sonuc}, {1, 2})

    # Duruma göre filtrelemeyi kontrol eder
    def test_duruma_gore_filtrele(self):
        self.depo.id_ile_bul(1).yayinla()
        self.assertEqual([oyun.game_id for oyun in self.depo.duruma_gore_filtrele("published")], [1])
        self.assertEqual(len(self.depo.duruma_gore_filtrele("draft")), 2)

    # Geçersiz durum adıyla filtrelemenin hata verdiğini kontrol eder
    def test_gecersiz_durumla_filtre(self):
        with self.assertRaises(ValueError):
            self.depo.duruma_gore_filtrele("silindi")

    # Paket seviyesine ve sınıfa göre filtrelemeyi kontrol eder
    def test_pakete_ve_sinifa_gore_filtrele(self):
        self.assertEqual(len(self.depo.pakete_gore_filtrele("premium")), 1)
        self.assertEqual(len(self.depo.sinifa_gore_filtrele(VirtualRealityGame)), 1)
        self.assertEqual(len(self.depo.sinifa_gore_filtrele(GameBase)), 3)

    # Deponun temizlendiğini ve döngüyle gezilebildiğini kontrol eder
    def test_dongu_ve_temizleme(self):
        self.assertEqual(len(list(self.depo)), 3)
        self.depo.temizle()
        self.assertEqual(len(self.depo), 0)


# Katalog servisinin iş kurallarını test eder
class TestKatalogServisi(unittest.TestCase):

    # Her testten önce üç oyunlu bir katalog servisi hazırlar
    def setUp(self):
        self.servis = KatalogServisi(OyunDeposu())
        for oyun in ornek_oyunlar_olustur():
            self.servis.oyun_ekle(oyun)

    # Tür kısaltmasıyla doğru sınıftan oyun oluşturulduğunu kontrol eder
    def test_oyun_olustur(self):
        oyun = self.servis.oyun_olustur("coklu", game_id=10, title="Kart", genre="strateji", min_tier="basic", en_fazla_oyuncu=6)
        self.assertIsInstance(oyun, MultiplayerGame)
        self.assertIn(10, self.servis.depo)

    # Bilinmeyen tür kısaltmasının hata verdiğini kontrol eder
    def test_bilinmeyen_tur_kodu(self):
        with self.assertRaises(GecersizOyunVerisiHatasi):
            self.servis.oyun_olustur("mobile", game_id=11, title="X", genre="y", min_tier="basic")

    # Oyun bilgilerinin güncellendiğini kontrol eder
    def test_oyun_guncelle(self):
        self.servis.oyun_guncelle(1, title="Space Race 2", bolum_sayisi=20)
        oyun = self.servis.oyun_getir(1)
        self.assertEqual(oyun.title, "Space Race 2")
        self.assertEqual(oyun.bolum_sayisi, 20)

    # Oyunda olmayan alanın güncellenemediğini kontrol eder
    def test_yanlis_alan_guncellenemez(self):
        with self.assertRaises(GecersizOyunVerisiHatasi):
            self.servis.oyun_guncelle(1, en_fazla_oyuncu=10)
        with self.assertRaises(GecersizOyunVerisiHatasi):
            self.servis.oyun_guncelle(1, play_count=100)

    # Kaldırılmış oyunun güncellenemediğini kontrol eder
    def test_kaldirilan_oyun_guncellenemez(self):
        self.servis.oyunu_kaldir(1)
        with self.assertRaises(GecersizDurumHatasi):
            self.servis.oyun_guncelle(1, title="Yeni")

    # Yayına alma, bakıma alma ve kaldırma işlemlerini kontrol eder
    def test_durum_islemleri(self):
        self.assertEqual(self.servis.oyun_yayinla(1).status, "published")
        self.assertEqual(self.servis.oyunu_bakima_al(1).status, "maintenance")
        self.assertEqual(self.servis.oyunu_kaldir(1).status, "removed")

    # yayinda_mi metodunun Oturum modülü için doğru cevap verdiğini kontrol eder
    def test_yayinda_mi(self):
        self.assertFalse(self.servis.yayinda_mi(1))
        self.servis.oyun_yayinla(1)
        self.assertTrue(self.servis.yayinda_mi(1))
        self.assertFalse(self.servis.yayinda_mi(999))

    # Oynanma kaydının sayacı artırdığını kontrol eder
    def test_oynanma_kaydet(self):
        self.servis.oyun_yayinla(2)
        self.servis.oynanma_kaydet(2)
        self.assertEqual(self.servis.oynanma_kaydet(2), 2)

    # Yayında olmayan oyun için oynanma kaydedilemediğini kontrol eder
    def test_yayinda_olmayan_oynanamaz(self):
        with self.assertRaises(GecersizDurumHatasi):
            self.servis.oynanma_kaydet(1)

    # Türe göre listelemenin alfabetik ve filtreli çalıştığını kontrol eder
    def test_ture_gore_listele(self):
        basliklar = [oyun.title for oyun in self.servis.ture_gore_listele("aksiyon")]
        self.assertEqual(basliklar, ["Arena Clash", "Space Race"])
        self.servis.oyun_yayinla(1)
        published = self.servis.ture_gore_listele("aksiyon", sadece_yayindakiler=True)
        self.assertEqual([oyun.game_id for oyun in published], [1])

    # Başlıkta arama yapmayı kontrol eder
    def test_basliga_gore_ara(self):
        self.assertEqual([oyun.game_id for oyun in self.servis.basliga_gore_ara("ARENA")], [2])
        self.assertEqual(len(self.servis.basliga_gore_ara("a")), 3)
        self.assertEqual(self.servis.basliga_gore_ara("zelda"), [])

    # Boş kelimeyle arama yapılamadığını kontrol eder
    def test_bos_kelimeyle_arama(self):
        with self.assertRaises(GecersizOyunVerisiHatasi):
            self.servis.basliga_gore_ara("  ")

    # Paket seviyesine göre oynanabilir oyunların listelendiğini kontrol eder
    def test_pakete_uygun_oyunlar(self):
        for game_id in (1, 2, 3):
            self.servis.oyun_yayinla(game_id)
        self.assertEqual(len(self.servis.pakete_uygun_oyunlar("basic")), 1)
        self.assertEqual(len(self.servis.pakete_uygun_oyunlar("premium")), 2)
        self.assertEqual(len(self.servis.pakete_uygun_oyunlar("family")), 3)

    # En çok oynanan oyunların doğru sıralandığını kontrol eder
    def test_en_cok_oynananlar(self):
        self.servis.oyun_yayinla(1)
        self.servis.oyun_yayinla(2)
        for _ in range(3):
            self.servis.oynanma_kaydet(2)
        self.servis.oynanma_kaydet(1)
        en_iyiler = self.servis.en_cok_oynananlar(2)
        self.assertEqual([oyun.game_id for oyun in en_iyiler], [2, 1])
        self.assertIn("1. Arena Clash", self.servis.en_cok_oynananlar_raporu(2))

    # Tür istatistiklerinin doğru hesaplandığını kontrol eder
    def test_tur_istatistikleri(self):
        self.servis.oyun_yayinla(1)
        self.servis.oynanma_kaydet(1)
        istatistik = self.servis.tur_istatistikleri()
        self.assertEqual(istatistik["aksiyon"], {"oyun_sayisi": 2, "oynanma": 1})
        self.assertEqual(istatistik["macera"]["oyun_sayisi"], 1)

    # Katalog özetinde her oyunun kendi tanıtımının kullanıldığını kontrol eder
    def test_katalog_ozeti(self):
        ozet = self.servis.katalog_ozeti()
        self.assertEqual(len(ozet), 3)
        self.assertIn("VR", ozet[2])

    # Bant genişliği raporunun sadece yayındaki oyunları içerdiğini kontrol eder
    def test_bant_genisligi_raporu(self):
        self.servis.oyun_yayinla(3)
        self.assertEqual(self.servis.bant_genisligi_raporu(), {"Deep Ocean VR": 50})


# Katalogdaki ek özellikleri (JSON, toplu işlem, çoklu filtre) test eder
class TestKatalogEkOzellikler(unittest.TestCase):

    # Her testten önce üç oyunlu bir katalog servisi hazırlar
    def setUp(self):
        self.servis = KatalogServisi(OyunDeposu())
        for oyun in ornek_oyunlar_olustur():
            self.servis.oyun_ekle(oyun)

    # Kataloğun JSON'a kaydedilip başka bir servise aynen yüklendiğini kontrol eder
    def test_json_aktar_ve_yukle(self):
        self.servis.oyun_yayinla(2)
        self.servis.oynanma_kaydet(2)
        with tempfile.TemporaryDirectory() as klasor:
            dosya_yolu = os.path.join(klasor, "katalog.json")
            self.assertEqual(self.servis.jsona_aktar(dosya_yolu), 3)
            diger = KatalogServisi(OyunDeposu())
            self.assertEqual(diger.jsondan_yukle(dosya_yolu), 3)
        oyun = diger.oyun_getir(2)
        self.assertIsInstance(oyun, MultiplayerGame)
        self.assertEqual(oyun.play_count, 1)
        self.assertEqual(oyun.status, "published")

    # Bilinmeyen sınıf adı içeren JSON dosyasının reddedildiğini kontrol eder
    def test_bilinmeyen_siniftan_yukleme(self):
        with tempfile.TemporaryDirectory() as klasor:
            dosya_yolu = os.path.join(klasor, "bozuk.json")
            with open(dosya_yolu, "w", encoding="utf-8") as dosya:
                json.dump([{"sinif": "MobileGame", "game_id": 9}], dosya)
            with self.assertRaises(GecersizOyunVerisiHatasi):
                KatalogServisi(OyunDeposu()).jsondan_yukle(dosya_yolu)

    # Olmayan dosyanın okunmaya çalışıldığında hata verdiğini kontrol eder
    def test_olmayan_dosyadan_yukleme(self):
        with self.assertRaises(GecersizOyunVerisiHatasi):
            self.servis.jsondan_yukle("olmayan_dosya.json")

    # Toplu yayına almada başarısız olanların ayrıca raporlandığını kontrol eder
    def test_toplu_yayinla(self):
        self.servis.oyunu_kaldir(3)
        basarisiz = self.servis.toplu_yayinla([1, 2, 3, 42])
        self.assertEqual(set(basarisiz), {3, 42})
        self.assertTrue(self.servis.yayinda_mi(1))
        self.assertTrue(self.servis.yayinda_mi(2))

    # Tür, durum ve sınıf filtrelerinin birlikte çalıştığını kontrol eder
    def test_oyunlari_filtrele(self):
        self.servis.oyun_yayinla(1)
        sonuc = self.servis.oyunlari_filtrele(genre="Aksiyon", status="published")
        self.assertEqual([oyun.game_id for oyun in sonuc], [1])
        sonuc = self.servis.oyunlari_filtrele(oyun_sinifi=VirtualRealityGame)
        self.assertEqual([oyun.game_id for oyun in sonuc], [3])
        self.assertEqual(len(self.servis.oyunlari_filtrele()), 3)


# Puanlama, öneri ve raporlama özelliklerini test eder
class TestPuanlamaVeRaporlar(unittest.TestCase):

    # Her testten önce üç oyunu yayında olan bir katalog servisi hazırlar
    def setUp(self):
        self.servis = KatalogServisi(OyunDeposu())
        for oyun in ornek_oyunlar_olustur():
            self.servis.oyun_ekle(oyun)
            self.servis.oyun_yayinla(oyun.game_id)

    # Puan ortalamasının doğru hesaplandığını kontrol eder
    def test_ortalama_puan(self):
        self.servis.oyun_puanla(1, 5)
        self.assertEqual(self.servis.oyun_puanla(1, 4), 4.5)
        oyun = self.servis.oyun_getir(1)
        self.assertEqual(oyun.puan_sayisi, 2)

    # Puan verilmemiş oyunun ortalamasının 0 olduğunu kontrol eder
    def test_puan_yokken_ortalama(self):
        self.assertEqual(self.servis.oyun_getir(2).ortalama_puan, 0.0)

    # Aralık dışındaki ya da tam sayı olmayan puanların reddedildiğini kontrol eder
    def test_gecersiz_puan(self):
        for puan in (0, 6, 3.5, "5", True):
            with self.assertRaises(GecersizOyunVerisiHatasi):
                self.servis.oyun_puanla(1, puan)

    # Yayında olmayan oyunun puanlanamadığını kontrol eder
    def test_puan_icin_yayinda_olmali(self):
        self.servis.oyunu_bakima_al(2)
        with self.assertRaises(GecersizDurumHatasi):
            self.servis.oyun_puanla(2, 4)

    # En yüksek puanlı oyunların sıralamasını kontrol eder
    def test_en_yuksek_puanlilar(self):
        self.servis.oyun_puanla(1, 3)
        self.servis.oyun_puanla(2, 5)
        self.servis.oyun_puanla(3, 4)
        self.servis.oyun_puanla(3, 4)
        en_iyiler = self.servis.en_yuksek_puanlilar(sinir=2)
        self.assertEqual([oyun.game_id for oyun in en_iyiler], [2, 3])
        self.assertEqual(len(self.servis.en_yuksek_puanlilar(en_az_puan_sayisi=2)), 1)

    # Önerilerin pakete uyduğunu ve sevilen türü öne aldığını kontrol eder
    def test_oner(self):
        self.assertEqual([oyun.game_id for oyun in self.servis.oner("basic")], [1])
        sonuc = self.servis.oner("family", sevilen_tur="macera")
        self.assertEqual(sonuc[0].game_id, 3)
        self.assertEqual(len(sonuc), 3)

    # Durum raporunun bütün durumları saydığını kontrol eder
    def test_durum_raporu(self):
        self.servis.oyunu_kaldir(3)
        rapor = self.servis.durum_raporu()
        self.assertEqual(rapor, {"draft": 0, "published": 2, "maintenance": 0, "removed": 1})

    # Oturum süresi tahminlerinin türe göre farklı olduğunu kontrol eder (çok biçimlilik)
    def test_oturum_suresi_raporu(self):
        rapor = self.servis.oturum_suresi_raporu()
        self.assertEqual(rapor, {"Space Race": 42, "Arena Clash": 25, "Deep Ocean VR": 20})

    # Az oynanan oyunların listelendiğini kontrol eder
    def test_az_oynananlar(self):
        self.servis.oynanma_kaydet(1)
        self.assertEqual({oyun.game_id for oyun in self.servis.az_oynananlar(0)}, {2, 3})
        self.assertEqual(len(self.servis.az_oynananlar(1)), 3)

    # Puanların JSON sözlüğüne yazılıp geri okunduğunu kontrol eder
    def test_puanlar_sozlukte(self):
        self.servis.oyun_puanla(3, 5)
        veri = self.servis.oyun_getir(3).sozluge_cevir()
        kopya = VirtualRealityGame.sozlukten_olustur(veri)
        self.assertEqual(kopya.ortalama_puan, 5.0)

    # Başlığa göre tam eşleşme ve alfabetik sıralamayı kontrol eder
    def test_depo_baslik_yardimcilari(self):
        depo = self.servis.depo
        self.assertEqual(len(depo.basliga_gore_bul("space race")), 1)
        self.assertEqual(depo.basliga_gore_bul("space"), [])
        self.assertEqual([oyun.game_id for oyun in depo.basliga_gore_sirala()], [2, 3, 1])


# Öne çıkanlar, değişiklik geçmişi, gelişmiş arama ve otomatik ID özelliklerini test eder
class TestOneCikanlarVeGecmis(unittest.TestCase):

    # Her testten önce üç oyunu yayında olan bir katalog servisi hazırlar
    def setUp(self):
        self.servis = KatalogServisi(OyunDeposu())
        for oyun in ornek_oyunlar_olustur():
            self.servis.oyun_ekle(oyun)
            self.servis.oyun_yayinla(oyun.game_id)

    # ID verilmeden oluşturulan oyuna sıradaki numaranın atandığını kontrol eder
    def test_otomatik_id(self):
        oyun = self.servis.oyun_olustur("vr", title="Sky VR", genre="uçuş", min_tier="premium", gerekli_gozluk="Valve Index")
        self.assertEqual(oyun.game_id, 4)
        self.assertEqual(OyunDeposu().siradaki_id(), 1)

    # Öne çıkarma ve listeden çıkarma işlemlerini kontrol eder
    def test_one_cikar_ve_cikar(self):
        self.servis.one_cikar(2)
        self.servis.one_cikar(1)
        self.assertEqual([oyun.game_id for oyun in self.servis.one_cikanlar()], [2, 1])
        self.servis.one_cikanlardan_cikar(2)
        self.assertEqual([oyun.game_id for oyun in self.servis.one_cikanlar()], [1])

    # Aynı oyunun iki kez öne çıkarılamadığını ve olmayanın çıkarılamadığını kontrol eder
    def test_one_cikarma_hatalari(self):
        self.servis.one_cikar(1)
        with self.assertRaises(GecersizOyunVerisiHatasi):
            self.servis.one_cikar(1)
        with self.assertRaises(GecersizOyunVerisiHatasi):
            self.servis.one_cikanlardan_cikar(3)

    # Yayında olmayan oyunun öne çıkarılamadığını ve listeden düştüğünü kontrol eder
    def test_one_cikan_yayinda_olmali(self):
        self.servis.one_cikar(3)
        self.servis.oyunu_bakima_al(3)
        self.assertEqual(self.servis.one_cikanlar(), [])
        with self.assertRaises(GecersizDurumHatasi):
            self.servis.one_cikar(3)

    # Öne çıkanlar sınırının aşılamadığını kontrol eder
    def test_one_cikanlar_siniri(self):
        for numara in range(4, 7):
            self.servis.oyun_olustur("tek", title=f"Oyun {numara}", genre="aksiyon", min_tier="basic", bolum_sayisi=3)
            self.servis.oyun_yayinla(numara)
        for game_id in range(1, 6):
            self.servis.one_cikar(game_id)
        with self.assertRaises(GecersizOyunVerisiHatasi):
            self.servis.one_cikar(6)

    # Güncellemelerin eski ve yeni değerleriyle kaydedildiğini kontrol eder
    def test_degisiklik_gecmisi(self):
        self.servis.oyun_guncelle(1, title="Space Race 2")
        self.servis.oyun_guncelle(2, en_fazla_oyuncu=100)
        gecmis = self.servis.degisiklik_gecmisi(1)
        self.assertEqual(gecmis, [{"game_id": 1, "alan": "title", "eski": "Space Race", "yeni": "Space Race 2"}])
        self.assertEqual(len(self.servis.degisiklik_gecmisi()), 2)

    # Hatalı alan içeren güncellemenin hiçbir alanı değiştirmediğini kontrol eder
    def test_guncelleme_ya_hep_ya_hic(self):
        with self.assertRaises(GecersizOyunVerisiHatasi):
            self.servis.oyun_guncelle(1, title="Yeni", en_fazla_oyuncu=5)
        self.assertEqual(self.servis.oyun_getir(1).title, "Space Race")
        self.assertEqual(self.servis.degisiklik_gecmisi(), [])

    # Gelişmiş aramada ölçütlerin birlikte uygulandığını kontrol eder
    def test_gelismis_arama(self):
        self.servis.oyun_puanla(2, 5)
        self.servis.oyun_puanla(1, 2)
        self.assertEqual([oyun.game_id for oyun in self.servis.gelismis_arama(genre="aksiyon", en_dusuk_puan=3)], [2])
        self.assertEqual([oyun.game_id for oyun in self.servis.gelismis_arama(kelime="ocean")], [3])
        self.assertEqual([oyun.game_id for oyun in self.servis.gelismis_arama(paket="basic")], [1])

    # Gelişmiş aramanın istenirse yayında olmayanları da getirdiğini kontrol eder
    def test_gelismis_arama_yayinda_olmayanlar(self):
        self.servis.oyunu_bakima_al(1)
        self.assertEqual(len(self.servis.gelismis_arama()), 2)
        self.assertEqual(len(self.servis.gelismis_arama(sadece_yayindakiler=False)), 3)

    # Katalog raporunun temel bilgileri içerdiğini kontrol eder
    def test_katalog_raporu(self):
        self.servis.oynanma_kaydet(2)
        self.servis.oyun_puanla(3, 4)
        rapor = self.servis.katalog_raporu()
        self.assertIn("Toplam oyun: 3", rapor)
        self.assertIn("En çok oynanan tür: aksiyon", rapor)
        self.assertIn("Deep Ocean VR (4.0)", rapor)

    # Sadece kaldırılmış oyunların kalıcı silinebildiğini kontrol eder
    def test_oyunu_sil(self):
        with self.assertRaises(GecersizDurumHatasi):
            self.servis.oyunu_sil(1)
        self.servis.oyunu_kaldir(1)
        silinen = self.servis.oyunu_sil(1)
        self.assertEqual(silinen.title, "Space Race")
        self.assertNotIn(1, self.servis.depo)
        with self.assertRaises(OyunBulunamadiHatasi):
            self.servis.oyun_getir(1)

    # Türdeki en çok oynanan oyunu bulmayı kontrol eder
    def test_turdeki_en_cok_oynanan(self):
        self.servis.oynanma_kaydet(1)
        self.servis.oynanma_kaydet(1)
        self.servis.oynanma_kaydet(2)
        self.assertEqual(self.servis.turdeki_en_cok_oynanan("aksiyon").game_id, 1)
        self.assertIsNone(self.servis.turdeki_en_cok_oynanan("spor"))

    # Tanıtımların tür adına göre gruplandığını kontrol eder (çok biçimlilik)
    def test_ture_gore_tanitimlar(self):
        gruplar = self.servis.ture_gore_tanitimlar()
        self.assertEqual(set(gruplar), {"Tek oyunculu", "Çok oyunculu", "Sanal gerçeklik"})
        self.assertIn("64 kişilik", gruplar["Çok oyunculu"][0])

    # Sınıf ve statik metotların nesne oluşturmadan da çalıştığını kontrol eder
    def test_sinif_ve_statik_metotlar(self):
        self.assertEqual(GameBase.metni_temizle("  Oyun ", "Başlık"), "Oyun")
        self.assertEqual(GameBase.puani_dogrula(3), 3)
        oyun = SinglePlayerGame.sozlukten_olustur({"game_id": 7, "title": "T", "genre": "g", "min_tier": "basic", "bolum_sayisi": 2})
        self.assertIsInstance(oyun, SinglePlayerGame)
        self.assertEqual(oyun.status, "draft")

    # Metin gösterimlerinin ve eşitlik karşılaştırmasının doğru çalıştığını kontrol eder
    def test_metin_gosterimi_ve_esitlik(self):
        oyun = self.servis.oyun_getir(2)
        self.assertEqual(str(oyun), "[2] Arena Clash (Çok oyunculu, aksiyon) - published")
        self.assertEqual(repr(oyun), "MultiplayerGame(game_id=2, title='Arena Clash')")
        self.assertEqual(oyun, MultiplayerGame(2, "Başka", "spor", "basic", 4))
        self.assertNotEqual(oyun, self.servis.oyun_getir(1))


if __name__ == "__main__":
    unittest.main()

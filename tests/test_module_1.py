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


if __name__ == "__main__":
    unittest.main()

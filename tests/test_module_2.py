import unittest

from app.modules.module_2 import (
    GameSessionBase,
    OturumHatasi,
    GecersizOturumVerisiHatasi,
    GecersizOturumDurumuHatasi,
    EsZamanliOturumHatasi,
    StandardSession,
    HighQualitySession,
    LowLatencySession,
    MobileSession,
    OturumServisi,
    OturumDeposu,
)


# Katalog modulu yerine testlerde kullanilan sahte sinif
class SahteKatalog:
    def __init__(self, yayindaki_oyunlar=None):
        if yayindaki_oyunlar is None:
            yayindaki_oyunlar = [1, 2, 3]
        self.yayindaki_oyunlar = yayindaki_oyunlar
        self.oynanma = {}

    def yayinda_mi(self, game_id):
        return game_id in self.yayindaki_oyunlar

    def oynanma_kaydet(self, game_id):
        self.oynanma[game_id] = self.oynanma.get(game_id, 0) + 1


# Oturum nesnesi olusturma ve dogrulama testleri
class TestOturumOlusturma(unittest.TestCase):
    def test_standart_oturum_olusur(self):
        oturum = StandardSession(1, "efe", 10)
        self.assertEqual(oturum.session_id, 1)
        self.assertEqual(oturum.player_id, "efe")
        self.assertEqual(oturum.game_id, 10)
        self.assertEqual(oturum.duration_minutes, 0)
        self.assertEqual(oturum.status, "queued")
        self.assertEqual(oturum.cozunurluk, "720p")

    def test_yuksek_kalite_oturum_olusur(self):
        oturum = HighQualitySession(2, "ali", 5, bit_hizi=60)
        self.assertEqual(oturum.bit_hizi, 60)
        self.assertEqual(oturum.status, "queued")

    def test_dusuk_gecikme_oturum_olusur(self):
        oturum = LowLatencySession(3, "ayse", 7, gecikme_hedefi_ms=25)
        self.assertEqual(oturum.gecikme_hedefi_ms, 25)
        self.assertEqual(oturum.tur_adi(), "low_latency")

    def test_soyut_sinif_olusturulamaz(self):
        with self.assertRaises(TypeError):
            GameSessionBase(1, "efe", 1)

    def test_negatif_session_id_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            StandardSession(-1, "efe", 1)

    def test_sifir_session_id_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            StandardSession(0, "efe", 1)

    def test_metin_session_id_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            StandardSession("1", "efe", 1)

    def test_bool_session_id_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            StandardSession(True, "efe", 1)

    def test_bos_oyuncu_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            StandardSession(1, "   ", 1)

    def test_sayi_oyuncu_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            StandardSession(1, 123, 1)

    def test_oyuncu_bosluklari_temizlenir(self):
        oturum = StandardSession(1, "  efe  ", 1)
        self.assertEqual(oturum.player_id, "efe")

    def test_negatif_game_id_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            StandardSession(1, "efe", -5)

    def test_negatif_sure_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            StandardSession(1, "efe", 1, duration_minutes=-10)

    def test_metin_sure_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            StandardSession(1, "efe", 1, duration_minutes="10")

    def test_gecersiz_durum_hata_verir(self):
        with self.assertRaises(GecersizOturumDurumuHatasi):
            StandardSession(1, "efe", 1, status="bekliyor")

    def test_gecersiz_cozunurluk_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            StandardSession(1, "efe", 1, cozunurluk="4k")

    def test_dusuk_bit_hizi_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            HighQualitySession(1, "efe", 1, bit_hizi=5)

    def test_yuksek_bit_hizi_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            HighQualitySession(1, "efe", 1, bit_hizi=500)

    def test_gecikme_sinir_disi_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            LowLatencySession(1, "efe", 1, gecikme_hedefi_ms=2)

    def test_gecikme_ondalik_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            LowLatencySession(1, "efe", 1, gecikme_hedefi_ms=20.5)

    def test_setter_sonradan_da_kontrol_eder(self):
        oturum = StandardSession(1, "efe", 1)
        with self.assertRaises(GecersizOturumVerisiHatasi):
            oturum.duration_minutes = -1

    def test_hatalar_ayni_ust_siniftan_gelir(self):
        self.assertTrue(issubclass(GecersizOturumVerisiHatasi, OturumHatasi))
        self.assertTrue(issubclass(GecersizOturumDurumuHatasi, OturumHatasi))


# Classmethod ve staticmethod testleri
class TestSinifVeStatikMetotlar(unittest.TestCase):
    def test_hd_olustur(self):
        oturum = StandardSession.hd_olustur(1, "efe", 1)
        self.assertEqual(oturum.cozunurluk, "1080p")

    def test_ultra_olustur(self):
        oturum = HighQualitySession.ultra_olustur(1, "efe", 1)
        self.assertEqual(oturum.bit_hizi, HighQualitySession.MAX_BIT_HIZI)

    def test_espor_olustur(self):
        oturum = LowLatencySession.espor_olustur(1, "efe", 1)
        self.assertTrue(oturum.rekabetci_mi())

    def test_sozlukten_olustur(self):
        veri = {"tur": "standard", "session_id": 4, "player_id": "efe", "game_id": 2, "cozunurluk": "480p"}
        oturum = StandardSession.sozlukten_olustur(veri)
        self.assertEqual(oturum.session_id, 4)
        self.assertEqual(oturum.cozunurluk, "480p")

    def test_sozluge_cevir_ve_geri_olustur(self):
        ilk = HighQualitySession(7, "ali", 3, bit_hizi=40, duration_minutes=15)
        kopya = HighQualitySession.sozlukten_olustur(ilk.sozluge_cevir())
        self.assertEqual(ilk, kopya)
        self.assertEqual(kopya.bit_hizi, 40)
        self.assertEqual(kopya.duration_minutes, 15)

    def test_olusturulan_sayisi_artar(self):
        GameSessionBase.sayaci_sifirla()
        StandardSession(1, "efe", 1)
        LowLatencySession(2, "efe", 1)
        self.assertEqual(GameSessionBase.olusturulan_sayisi(), 2)

    def test_durum_gecerli_mi(self):
        self.assertTrue(GameSessionBase.durum_gecerli_mi("running"))
        self.assertFalse(GameSessionBase.durum_gecerli_mi("deleted"))

    def test_gecis_mumkun_mu(self):
        self.assertTrue(GameSessionBase.gecis_mumkun_mu("queued", "running"))
        self.assertTrue(GameSessionBase.gecis_mumkun_mu("paused", "finished"))
        self.assertFalse(GameSessionBase.gecis_mumkun_mu("queued", "paused"))
        self.assertFalse(GameSessionBase.gecis_mumkun_mu("finished", "running"))

    def test_dakikayi_saate_cevir(self):
        self.assertEqual(GameSessionBase.dakikayi_saate_cevir(90), 1.5)
        self.assertEqual(GameSessionBase.dakikayi_saate_cevir(0), 0)

    def test_cozunurluk_carpani(self):
        self.assertEqual(StandardSession.cozunurluk_carpani("1080p"), 1.2)
        self.assertEqual(StandardSession.cozunurluk_carpani("720p"), 1.0)
        self.assertEqual(StandardSession.cozunurluk_carpani("480p"), 0.8)

    def test_bit_hizi_farki(self):
        self.assertEqual(HighQualitySession.bit_hizi_farki(50), 30)
        self.assertEqual(HighQualitySession.bit_hizi_farki(15), 0)

    def test_gecikme_ek_ucreti(self):
        self.assertEqual(LowLatencySession.gecikme_ek_ucreti(10), 0.05)
        self.assertEqual(LowLatencySession.gecikme_ek_ucreti(40), 0.02)
        self.assertEqual(LowLatencySession.gecikme_ek_ucreti(80), 0.0)

    def test_para_ve_sure_formatla(self):
        self.assertEqual(OturumServisi.para_formatla(3.5), "3.50 TL")
        self.assertEqual(OturumServisi.sure_formatla(135), "2 sa 15 dk")

    def test_desteklenen_turler(self):
        turler = OturumServisi.desteklenen_turler()
        self.assertIn("standard", turler)
        self.assertIn("high_quality", turler)
        self.assertIn("low_latency", turler)

    def test_tur_sinifi(self):
        self.assertIs(OturumServisi.tur_sinifi("low_latency"), LowLatencySession)
        with self.assertRaises(GecersizOturumVerisiHatasi):
            OturumServisi.tur_sinifi("vr")


# Durum gecisi testleri
class TestDurumGecisleri(unittest.TestCase):
    def setUp(self):
        self.oturum = StandardSession(1, "efe", 1)

    def test_baslat(self):
        self.oturum.baslat()
        self.assertEqual(self.oturum.status, "running")
        self.assertTrue(self.oturum.aktif_mi())

    def test_duraklat_ve_devam_et(self):
        self.oturum.baslat()
        self.oturum.duraklat()
        self.assertEqual(self.oturum.status, "paused")
        self.oturum.devam_et()
        self.assertEqual(self.oturum.status, "running")

    def test_calisirken_bitir(self):
        self.oturum.baslat()
        self.oturum.bitir()
        self.assertTrue(self.oturum.bitti_mi())
        self.assertFalse(self.oturum.aktif_mi())

    def test_duraklatilmisken_bitir(self):
        self.oturum.baslat()
        self.oturum.duraklat()
        self.oturum.bitir()
        self.assertEqual(self.oturum.status, "finished")

    def test_baslamadan_duraklatilamaz(self):
        with self.assertRaises(GecersizOturumDurumuHatasi):
            self.oturum.duraklat()

    def test_baslamadan_bitirilemez(self):
        with self.assertRaises(GecersizOturumDurumuHatasi):
            self.oturum.bitir()

    def test_iki_kez_baslatilamaz(self):
        self.oturum.baslat()
        with self.assertRaises(GecersizOturumDurumuHatasi):
            self.oturum.baslat()

    def test_calisan_oturum_devam_ettirilemez(self):
        self.oturum.baslat()
        with self.assertRaises(GecersizOturumDurumuHatasi):
            self.oturum.devam_et()

    def test_biten_oturum_tekrar_baslamaz(self):
        self.oturum.baslat()
        self.oturum.bitir()
        with self.assertRaises(GecersizOturumDurumuHatasi):
            self.oturum.baslat()

    def test_biten_oturum_duraklatilamaz(self):
        self.oturum.baslat()
        self.oturum.bitir()
        with self.assertRaises(GecersizOturumDurumuHatasi):
            self.oturum.duraklat()

    def test_sure_ekle(self):
        self.oturum.baslat()
        self.oturum.sure_ekle(30)
        self.oturum.sure_ekle(15)
        self.assertEqual(self.oturum.duration_minutes, 45)
        self.assertEqual(self.oturum.saat_cinsinden_sure(), 0.75)

    def test_duraklatilmisken_sure_eklenemez(self):
        self.oturum.baslat()
        self.oturum.duraklat()
        with self.assertRaises(GecersizOturumDurumuHatasi):
            self.oturum.sure_ekle(10)

    def test_negatif_sure_eklenemez(self):
        self.oturum.baslat()
        with self.assertRaises(GecersizOturumVerisiHatasi):
            self.oturum.sure_ekle(-5)

    def test_status_ile_bitmis_oturum_geri_alinamaz(self):
        self.oturum.baslat()
        self.oturum.bitir()
        with self.assertRaises(GecersizOturumDurumuHatasi):
            self.oturum.status = "queued"
        self.assertEqual(self.oturum.status, "finished")

    def test_status_ile_izinli_gecis_yapilir(self):
        self.oturum.status = "running"
        self.assertEqual(self.oturum.status, "running")

    def test_yuksek_kalite_bit_hizi_degistir(self):
        oturum = HighQualitySession(2, "efe", 1, bit_hizi=30)
        oturum.baslat()
        oturum.bit_hizi_degistir(80)
        self.assertEqual(oturum.bit_hizi, 80)

    def test_biten_oturumun_bit_hizi_degismez(self):
        oturum = HighQualitySession(2, "efe", 1)
        oturum.baslat()
        oturum.bitir()
        with self.assertRaises(GecersizOturumDurumuHatasi):
            oturum.bit_hizi_degistir(50)


# Her oturum turunun maliyet hesabi testleri
class TestMaliyetHesabi(unittest.TestCase):
    def test_bos_oturum_maliyeti_sifir(self):
        self.assertEqual(StandardSession(1, "efe", 1).maliyet_hesapla(), 0)
        self.assertEqual(HighQualitySession(2, "efe", 1).maliyet_hesapla(), 0)
        self.assertEqual(LowLatencySession(3, "efe", 1).maliyet_hesapla(), 0)

    def test_standart_720p(self):
        oturum = StandardSession(1, "efe", 1, duration_minutes=60)
        self.assertEqual(oturum.maliyet_hesapla(), 3.0)

    def test_standart_1080p(self):
        oturum = StandardSession(1, "efe", 1, cozunurluk="1080p", duration_minutes=60)
        self.assertEqual(oturum.maliyet_hesapla(), 3.6)

    def test_standart_480p(self):
        oturum = StandardSession(1, "efe", 1, cozunurluk="480p", duration_minutes=50)
        self.assertEqual(oturum.maliyet_hesapla(), 2.0)

    def test_yuksek_kalite_temel_bit_hizi(self):
        oturum = HighQualitySession(1, "efe", 1, bit_hizi=20, duration_minutes=60)
        self.assertEqual(oturum.maliyet_hesapla(), 7.2)

    def test_yuksek_kalite_fark_ucreti(self):
        oturum = HighQualitySession(1, "efe", 1, bit_hizi=50, duration_minutes=60)
        self.assertEqual(oturum.maliyet_hesapla(), 10.8)

    def test_dusuk_gecikme_rekabetci(self):
        oturum = LowLatencySession(1, "efe", 1, gecikme_hedefi_ms=15, duration_minutes=60)
        self.assertEqual(oturum.maliyet_hesapla(), 7.8)

    def test_dusuk_gecikme_orta(self):
        oturum = LowLatencySession(1, "efe", 1, gecikme_hedefi_ms=40, duration_minutes=60)
        self.assertEqual(oturum.maliyet_hesapla(), 6.0)

    def test_dusuk_gecikme_ek_ucretsiz(self):
        oturum = LowLatencySession(1, "efe", 1, gecikme_hedefi_ms=80, duration_minutes=60)
        self.assertEqual(oturum.maliyet_hesapla(), 4.8)

    def test_yuksek_kalite_standarttan_pahali(self):
        standart = StandardSession(1, "efe", 1, duration_minutes=60)
        kaliteli = HighQualitySession(2, "efe", 1, duration_minutes=60)
        self.assertGreater(kaliteli.maliyet_hesapla(), standart.maliyet_hesapla())

    def test_cok_bicimli_maliyet(self):
        oturumlar = [
            StandardSession(1, "efe", 1, duration_minutes=60),
            HighQualitySession(2, "efe", 1, bit_hizi=50, duration_minutes=60),
            LowLatencySession(3, "efe", 1, gecikme_hedefi_ms=15, duration_minutes=60),
        ]
        sonuclar = [o.maliyet_hesapla() for o in oturumlar]
        self.assertEqual(sonuclar, [3.0, 10.8, 7.8])

    def test_cok_bicimli_tanit(self):
        oturumlar = [
            StandardSession(1, "efe", 1),
            HighQualitySession(2, "efe", 1),
            LowLatencySession(3, "efe", 1),
        ]
        metinler = [o.tanit() for o in oturumlar]
        self.assertTrue(metinler[0].startswith("Standart"))
        self.assertTrue(metinler[1].startswith("Yuksek kalite"))
        self.assertTrue(metinler[2].startswith("Dusuk gecikme"))


# OturumDeposu testleri
class TestOturumDeposu(unittest.TestCase):
    def setUp(self):
        self.depo = OturumDeposu()
        self.o1 = StandardSession(1, "efe", 1)
        self.o2 = HighQualitySession(2, "efe", 2)
        self.o3 = LowLatencySession(3, "ali", 1)
        self.depo.ekle(self.o1)
        self.depo.ekle(self.o2)
        self.depo.ekle(self.o3)

    def test_ekle_ve_say(self):
        self.assertEqual(self.depo.sayi(), 3)
        self.assertEqual(len(self.depo), 3)

    def test_ayni_id_iki_kez_eklenemez(self):
        with self.assertRaises(OturumHatasi):
            self.depo.ekle(StandardSession(1, "baska", 5))

    def test_oturum_olmayan_eklenemez(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            self.depo.ekle("oturum")

    def test_id_ile_bul(self):
        self.assertIs(self.depo.id_ile_bul(2), self.o2)

    def test_olmayan_id_none_doner(self):
        self.assertIsNone(self.depo.id_ile_bul(99))

    def test_sil(self):
        silinen = self.depo.sil(1)
        self.assertIs(silinen, self.o1)
        self.assertEqual(self.depo.sayi(), 2)
        self.assertNotIn(1, self.depo)

    def test_olmayan_silinemez(self):
        with self.assertRaises(OturumHatasi):
            self.depo.sil(99)

    def test_oyuncuya_gore(self):
        sonuc = self.depo.oyuncuya_gore("efe")
        self.assertEqual(len(sonuc), 2)
        self.assertIn(self.o1, sonuc)
        self.assertIn(self.o2, sonuc)

    def test_oyuncuya_gore_bos(self):
        self.assertEqual(self.depo.oyuncuya_gore("yok"), [])

    def test_duruma_gore(self):
        self.o1.baslat()
        self.assertEqual(self.depo.duruma_gore("running"), [self.o1])
        self.assertEqual(len(self.depo.duruma_gore("queued")), 2)

    def test_gecersiz_durumla_filtre_hata_verir(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            self.depo.duruma_gore("silindi")

    def test_oyuna_gore(self):
        self.assertEqual(len(self.depo.oyuna_gore(1)), 2)

    def test_ture_gore(self):
        self.assertEqual(self.depo.ture_gore(LowLatencySession), [self.o3])

    def test_yeni_id_bos_id_verir(self):
        self.assertEqual(self.depo.yeni_id(), 4)
        self.assertEqual(self.depo.yeni_id(), 5)

    def test_temizle(self):
        self.depo.temizle()
        self.assertEqual(self.depo.sayi(), 0)
        self.assertEqual(self.depo.yeni_id(), 1)

    def test_var_mi(self):
        self.assertTrue(self.depo.var_mi(3))
        self.assertFalse(self.depo.var_mi(30))


# OturumServisi testleri
class TestOturumServisi(unittest.TestCase):
    def setUp(self):
        self.katalog = SahteKatalog()
        self.depo = OturumDeposu()
        self.servis = OturumServisi(self.depo, self.katalog)

    def test_oturum_baslat(self):
        oturum = self.servis.oturum_baslat("standard", "efe", 1)
        self.assertEqual(oturum.status, "running")
        self.assertEqual(self.depo.sayi(), 1)

    def test_ek_ozellikle_baslat(self):
        oturum = self.servis.oturum_baslat("high_quality", "efe", 1, bit_hizi=70)
        self.assertIsInstance(oturum, HighQualitySession)
        self.assertEqual(oturum.bit_hizi, 70)

    def test_yayinda_olmayan_oyun(self):
        with self.assertRaises(OturumHatasi):
            self.servis.oturum_baslat("standard", "efe", 99)
        self.assertEqual(self.depo.sayi(), 0)

    def test_bilinmeyen_tur(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            self.servis.oturum_baslat("vr", "efe", 1)

    def test_es_zamanli_limit(self):
        for _ in range(OturumServisi.MAX_ES_ZAMANLI):
            self.servis.oturum_baslat("standard", "efe", 1)
        with self.assertRaises(OturumHatasi):
            self.servis.oturum_baslat("standard", "efe", 1)

    def test_limit_baska_oyuncuyu_etkilemez(self):
        for _ in range(OturumServisi.MAX_ES_ZAMANLI):
            self.servis.oturum_baslat("standard", "efe", 1)
        oturum = self.servis.oturum_baslat("standard", "ali", 1)
        self.assertEqual(oturum.player_id, "ali")

    def test_duraklat_ve_surdur(self):
        oturum = self.servis.oturum_baslat("standard", "efe", 1)
        self.servis.oturum_duraklat(oturum.session_id)
        self.assertEqual(oturum.status, "paused")
        self.servis.oturum_surdur(oturum.session_id)
        self.assertEqual(oturum.status, "running")

    def test_olmayan_oturum_duraklatilamaz(self):
        with self.assertRaises(OturumHatasi):
            self.servis.oturum_duraklat(50)

    def test_bitirince_katalog_kaydi(self):
        oturum = self.servis.oturum_baslat("standard", "efe", 2)
        self.servis.oturum_bitir(oturum.session_id)
        self.assertEqual(oturum.status, "finished")
        self.assertEqual(self.katalog.oynanma[2], 1)

    def test_iki_kez_bitirilemez(self):
        oturum = self.servis.oturum_baslat("standard", "efe", 2)
        self.servis.oturum_bitir(oturum.session_id)
        with self.assertRaises(GecersizOturumDurumuHatasi):
            self.servis.oturum_bitir(oturum.session_id)
        self.assertEqual(self.katalog.oynanma[2], 1)

    def test_servis_maliyet_hesapla(self):
        oturum = self.servis.oturum_baslat("standard", "efe", 1)
        self.servis.sure_ekle(oturum.session_id, 60)
        self.assertEqual(self.servis.maliyet_hesapla(oturum.session_id), 3.0)

    def test_oyuncu_toplam_maliyet(self):
        a = self.servis.oturum_baslat("standard", "efe", 1)
        b = self.servis.oturum_baslat("low_latency", "efe", 1, gecikme_hedefi_ms=80)
        self.servis.sure_ekle(a.session_id, 60)
        self.servis.sure_ekle(b.session_id, 60)
        self.assertEqual(self.servis.oyuncu_toplam_maliyet("efe"), 7.8)

    def test_oyuncu_gecmisi_sirali(self):
        self.servis.oturum_baslat("standard", "efe", 1)
        self.servis.oturum_baslat("standard", "ali", 1)
        self.servis.oturum_baslat("low_latency", "efe", 2)
        gecmis = self.servis.oyuncu_gecmisi("efe")
        self.assertEqual([o.session_id for o in gecmis], [1, 3])

    def test_oyuncu_toplam_sure(self):
        a = self.servis.oturum_baslat("standard", "efe", 1)
        b = self.servis.oturum_baslat("standard", "efe", 2)
        self.servis.sure_ekle(a.session_id, 20)
        self.servis.sure_ekle(b.session_id, 25)
        self.assertEqual(self.servis.oyuncu_toplam_sure("efe"), 45)

    def test_es_zamanli_sayi(self):
        a = self.servis.oturum_baslat("standard", "efe", 1)
        self.servis.oturum_baslat("standard", "ali", 1)
        b = self.servis.oturum_baslat("standard", "efe", 2)
        self.servis.oturum_duraklat(b.session_id)
        self.assertEqual(self.servis.es_zamanli_oturum_sayisi(), 3)
        self.assertEqual(self.servis.es_zamanli_oturum_sayisi("efe"), 2)
        self.servis.oturum_bitir(a.session_id)
        self.assertEqual(self.servis.es_zamanli_oturum_sayisi("efe"), 1)

    def test_aktif_oturumlar(self):
        a = self.servis.oturum_baslat("standard", "efe", 1)
        self.servis.oturum_baslat("standard", "ali", 1)
        self.servis.oturum_bitir(a.session_id)
        self.assertEqual(len(self.servis.aktif_oturumlar()), 1)

    def test_tum_oturumlari_tanit(self):
        self.servis.oturum_baslat("standard", "efe", 1)
        self.servis.oturum_baslat("high_quality", "efe", 1)
        metinler = self.servis.tum_oturumlari_tanit()
        self.assertEqual(len(metinler), 2)
        self.assertIn("Standart", metinler[0])

    def test_maliyet_raporu_ve_gelir(self):
        a = self.servis.oturum_baslat("standard", "efe", 1)
        b = self.servis.oturum_baslat("high_quality", "ali", 1, bit_hizi=50)
        self.servis.sure_ekle(a.session_id, 60)
        self.servis.sure_ekle(b.session_id, 60)
        rapor = self.servis.maliyet_raporu()
        self.assertEqual(rapor[a.session_id], 3.0)
        self.assertEqual(rapor[b.session_id], 10.8)
        self.assertEqual(self.servis.toplam_gelir(), 13.8)

    def test_en_pahali_oturum(self):
        a = self.servis.oturum_baslat("standard", "efe", 1)
        b = self.servis.oturum_baslat("high_quality", "ali", 1)
        self.servis.sure_ekle(a.session_id, 60)
        self.servis.sure_ekle(b.session_id, 60)
        self.assertIs(self.servis.en_pahali_oturum(), b)

    def test_bos_depoda_en_pahali_none(self):
        self.assertIsNone(self.servis.en_pahali_oturum())

    def test_tur_dagilimi(self):
        self.servis.oturum_baslat("standard", "efe", 1)
        self.servis.oturum_baslat("standard", "ali", 1)
        self.servis.oturum_baslat("low_latency", "ayse", 1)
        self.assertEqual(self.servis.tur_dagilimi(), {"standard": 2, "low_latency": 1})

    def test_oyuncunun_oturumlarini_bitir(self):
        self.servis.oturum_baslat("standard", "efe", 1)
        self.servis.oturum_baslat("standard", "efe", 2)
        self.servis.oturum_baslat("standard", "ali", 1)
        bitenler = self.servis.oyuncunun_oturumlarini_bitir("efe")
        self.assertEqual(len(bitenler), 2)
        self.assertEqual(self.servis.es_zamanli_oturum_sayisi("efe"), 0)
        self.assertEqual(self.katalog.oynanma, {1: 1, 2: 1})

    def test_aktif_oturum_silinemez(self):
        oturum = self.servis.oturum_baslat("standard", "efe", 1)
        with self.assertRaises(GecersizOturumDurumuHatasi):
            self.servis.oturum_sil(oturum.session_id)

    def test_biten_oturum_silinir(self):
        oturum = self.servis.oturum_baslat("standard", "efe", 1)
        self.servis.oturum_bitir(oturum.session_id)
        self.servis.oturum_sil(oturum.session_id)
        self.assertEqual(self.depo.sayi(), 0)


# 60 dakikayi gecen oturumlarda saatlik ek ucret testleri
class TestUzunSureEkUcreti(unittest.TestCase):
    def test_60_dakikada_ek_ucret_yok(self):
        oturum = StandardSession(1, "efe", 1, duration_minutes=60)
        self.assertEqual(oturum.uzun_sure_ek_ucreti(), 0)

    def test_61_dakikada_bir_saat_ek_ucret(self):
        oturum = StandardSession(1, "efe", 1, duration_minutes=61)
        self.assertEqual(oturum.uzun_sure_ek_ucreti(), 0.5)

    def test_120_dakikada_bir_saat_ek_ucret(self):
        oturum = StandardSession(1, "efe", 1, duration_minutes=120)
        self.assertEqual(oturum.uzun_sure_ek_ucreti(), 0.5)

    def test_150_dakikada_iki_saat_ek_ucret(self):
        oturum = StandardSession(1, "efe", 1, duration_minutes=150)
        self.assertEqual(oturum.uzun_sure_ek_ucreti(), 1.0)

    def test_standart_maliyete_eklenir(self):
        oturum = StandardSession(1, "efe", 1, duration_minutes=100)
        self.assertEqual(oturum.maliyet_hesapla(), 5.5)

    def test_yuksek_kalite_maliyete_eklenir(self):
        oturum = HighQualitySession(1, "efe", 1, bit_hizi=20, duration_minutes=90)
        self.assertEqual(oturum.maliyet_hesapla(), 11.3)

    def test_dusuk_gecikme_maliyete_eklenir(self):
        oturum = LowLatencySession(1, "efe", 1, gecikme_hedefi_ms=80, duration_minutes=90)
        self.assertEqual(oturum.maliyet_hesapla(), 7.7)

    def test_mobil_maliyete_eklenir(self):
        oturum = MobileSession(1, "efe", 1, duration_minutes=180)
        self.assertEqual(oturum.maliyet_hesapla(), 6.4)


# Ayni oyuncunun ayni anda ikinci oturum acamamasi testleri
class TestTekOturumModu(unittest.TestCase):
    def setUp(self):
        self.servis = OturumServisi(OturumDeposu(), SahteKatalog(), tek_oturum_modu=True)

    def test_ikinci_oturum_acilamaz(self):
        self.servis.oturum_baslat("standard", "efe", 1)
        with self.assertRaises(EsZamanliOturumHatasi):
            self.servis.oturum_baslat("low_latency", "efe", 2)

    def test_duraklatilmis_oturum_da_sayilir(self):
        oturum = self.servis.oturum_baslat("standard", "efe", 1)
        self.servis.oturum_duraklat(oturum.session_id)
        with self.assertRaises(EsZamanliOturumHatasi):
            self.servis.oturum_baslat("standard", "efe", 1)

    def test_bitince_yeni_oturum_acilir(self):
        oturum = self.servis.oturum_baslat("standard", "efe", 1)
        self.servis.oturum_bitir(oturum.session_id)
        yeni = self.servis.oturum_baslat("standard", "efe", 1)
        self.assertEqual(yeni.status, "running")

    def test_farkli_oyuncu_acabilir(self):
        self.servis.oturum_baslat("standard", "efe", 1)
        oturum = self.servis.oturum_baslat("standard", "ali", 1)
        self.assertEqual(oturum.player_id, "ali")

    def test_hata_oturum_hatasindan_turer(self):
        self.assertTrue(issubclass(EsZamanliOturumHatasi, OturumHatasi))


# Yeni eklenen MobileSession testleri
class TestMobileSession(unittest.TestCase):
    def test_olusturma(self):
        oturum = MobileSession(1, "efe", 1)
        self.assertEqual(oturum.cihaz, "android")
        self.assertFalse(oturum.mobil_veri)
        self.assertEqual(oturum.tur_adi(), "mobile")

    def test_gecersiz_cihaz(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            MobileSession(1, "efe", 1, cihaz="windows")

    def test_mobil_veri_bool_olmali(self):
        with self.assertRaises(GecersizOturumVerisiHatasi):
            MobileSession(1, "efe", 1, mobil_veri="evet")

    def test_wifi_maliyeti(self):
        oturum = MobileSession(1, "efe", 1, duration_minutes=60)
        self.assertEqual(oturum.maliyet_hesapla(), 1.8)

    def test_mobil_veri_maliyeti(self):
        oturum = MobileSession(1, "efe", 1, mobil_veri=True, duration_minutes=60)
        self.assertEqual(oturum.maliyet_hesapla(), 2.4)

    def test_tanit(self):
        oturum = MobileSession(1, "efe", 1, cihaz="ios", mobil_veri=True)
        self.assertIn("ios", oturum.tanit())
        self.assertIn("mobil veri", oturum.tanit())

    def test_ios_olustur(self):
        self.assertEqual(MobileSession.ios_olustur(1, "efe", 1).cihaz, "ios")

    def test_cihaz_destekleniyor_mu(self):
        self.assertTrue(MobileSession.cihaz_destekleniyor_mu("android"))
        self.assertFalse(MobileSession.cihaz_destekleniyor_mu("ps5"))

    def test_sozluk_donusumu(self):
        ilk = MobileSession(3, "efe", 2, cihaz="ios", mobil_veri=True, duration_minutes=20)
        kopya = MobileSession.sozlukten_olustur(ilk.sozluge_cevir())
        self.assertEqual(kopya.cihaz, "ios")
        self.assertTrue(kopya.mobil_veri)

    def test_servisten_baslatilir(self):
        servis = OturumServisi(OturumDeposu(), SahteKatalog())
        oturum = servis.oturum_baslat("mobile", "efe", 1, cihaz="ios")
        self.assertIsInstance(oturum, MobileSession)
        self.assertIn("mobile", OturumServisi.desteklenen_turler())

    def test_cok_bicimlilige_katilir(self):
        oturumlar = [
            StandardSession(1, "efe", 1, duration_minutes=60),
            MobileSession(2, "efe", 1, duration_minutes=60),
        ]
        self.assertEqual([o.maliyet_hesapla() for o in oturumlar], [3.0, 1.8])


if __name__ == "__main__":
    unittest.main()

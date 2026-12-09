from app.modules.module_2 import (
    OturumDeposu,
    OturumServisi,
    OturumHatasi,
    GecersizOturumDurumuHatasi,
    EsZamanliOturumHatasi,
)


# Katalog modulu baglanana kadar kullanilan basit sahte katalog
class DemoKatalog:
    def __init__(self):
        self.yayindaki_oyunlar = {1: "Uzay Savasi", 2: "Futbol 26", 3: "Yaris Pro"}
        self.oynanma = {}

    def yayinda_mi(self, game_id):
        return game_id in self.yayindaki_oyunlar

    def oynanma_kaydet(self, game_id):
        self.oynanma[game_id] = self.oynanma.get(game_id, 0) + 1


def baslik_yaz(metin):
    print()
    print("=" * 50)
    print(metin)
    print("=" * 50)


def calistir():
    katalog = DemoKatalog()
    depo = OturumDeposu()
    servis = OturumServisi(depo, katalog)

    baslik_yaz("1) Oturumlar baslatiliyor")
    o1 = servis.oturum_baslat("standard", "efe", 1, cozunurluk="1080p")
    o2 = servis.oturum_baslat("high_quality", "efe", 2, bit_hizi=50)
    o3 = servis.oturum_baslat("low_latency", "ali", 3, gecikme_hedefi_ms=15)
    for o in (o1, o2, o3):
        print(o)

    baslik_yaz("2) Yayinda olmayan oyun deneniyor")
    try:
        servis.oturum_baslat("standard", "ali", 99)
    except OturumHatasi as hata:
        print("Hata:", hata)

    baslik_yaz("3) Oynama sureleri ekleniyor")
    servis.sure_ekle(o1.session_id, 45)
    servis.sure_ekle(o2.session_id, 30)
    servis.sure_ekle(o3.session_id, 90)
    print("Eklendi.")

    baslik_yaz("4) Duraklat / devam et")
    servis.oturum_duraklat(o2.session_id)
    print(o2)
    try:
        servis.sure_ekle(o2.session_id, 10)
    except GecersizOturumDurumuHatasi as hata:
        print("Hata:", hata)
    servis.oturum_surdur(o2.session_id)
    print(o2)

    baslik_yaz("5) Cok bicimlilik: tanit()")
    for satir in servis.tum_oturumlari_tanit():
        print("-", satir)

    baslik_yaz("6) Cok bicimlilik: maliyet_hesapla()")
    for oturum in depo.tumu():
        print(f"{oturum.tur_adi():<14} -> {OturumServisi.para_formatla(oturum.maliyet_hesapla())}")

    baslik_yaz("7) Oturumlar bitiriliyor")
    servis.oturum_bitir(o1.session_id)
    servis.oturum_bitir(o3.session_id)
    print("Aktif oturum sayisi:", servis.es_zamanli_oturum_sayisi())
    print("Katalog oynanma kayitlari:", katalog.oynanma)

    baslik_yaz("8) Oyuncu raporu")
    for oturum in servis.oyuncu_gecmisi("efe"):
        print(oturum)
    print("efe toplam sure:", OturumServisi.sure_formatla(servis.oyuncu_toplam_sure("efe")))
    print("efe toplam maliyet:", OturumServisi.para_formatla(servis.oyuncu_toplam_maliyet("efe")))
    print("Toplam gelir:", OturumServisi.para_formatla(servis.toplam_gelir()))
    print("Tur dagilimi:", servis.tur_dagilimi())

    baslik_yaz("9) Mobil oturum ve 60 dk ustu ek ucret")
    mobil = servis.oturum_baslat("mobile", "ayse", 2, cihaz="ios", mobil_veri=True)
    servis.sure_ekle(mobil.session_id, 130)
    print(mobil.tanit())
    print("Uzun sure ek ucreti:", OturumServisi.para_formatla(mobil.uzun_sure_ek_ucreti()))
    print("Toplam maliyet:", OturumServisi.para_formatla(mobil.maliyet_hesapla()))

    baslik_yaz("10) Tek oturum modu")
    tek_servis = OturumServisi(OturumDeposu(), katalog, tek_oturum_modu=True)
    tek_servis.oturum_baslat("standard", "can", 1)
    try:
        tek_servis.oturum_baslat("low_latency", "can", 2)
    except EsZamanliOturumHatasi as hata:
        print("Hata:", hata)


if __name__ == "__main__":
    calistir()

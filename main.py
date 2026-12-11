import importlib

from app.modules.module_1 import SinglePlayerGame, MultiplayerGame, VirtualRealityGame, KatalogServisi, OyunDeposu
from app.modules.module_2 import OturumServisi, OturumDeposu, OturumHatasi

MODULLER = {
    "1": ("Katalog Modulu", "app.modules.module_1.demo"),
    "2": ("Oturum Yonetim Modulu", "app.modules.module_2.demo"),
}


# Menuyu ekrana yazar
def menu_yaz():
    print()
    print("=" * 40)
    print("   BULUT OYUN PLATFORMU")
    print("=" * 40)
    for numara, (ad, _) in MODULLER.items():
        print(f"{numara}) {ad}")
    print("3) Entegrasyon senaryosu")
    print("0) Cikis")


# Secilen modulun demo dosyasini calistirir, hazir degilse haber verir
def modul_calistir(numara):
    ad, yol = MODULLER[numara]
    try:
        demo = importlib.import_module(yol)
    except ImportError:
        print(f"{ad} henuz hazir degil.")
        return
    fonksiyon = getattr(demo, "calistir", None) or getattr(demo, "katalog_demosunu_calistir", None)
    if fonksiyon is None:
        print(f"{ad} icin demo fonksiyonu bulunamadi.")
        return
    fonksiyon()


# Katalog ve Oturum modullerini birlikte calistiran senaryo
def entegrasyon_senaryosu():
    print("\n=== ENTEGRASYON SENARYOSU: KATALOG + OTURUM ===\n")

    # Adim 1 (Katalog): oyunlar eklenir, yayina alinir, biri kaldirilir
    katalog = KatalogServisi(OyunDeposu())
    katalog.oyun_ekle(SinglePlayerGame(1, "Space Race", "aksiyon", "basic", 12))
    katalog.oyun_ekle(MultiplayerGame(2, "Arena Clash", "aksiyon", "premium", 64))
    katalog.oyun_ekle(VirtualRealityGame(3, "Deep Ocean VR", "macera", "family", "Meta Quest 3"))
    katalog.toplu_yayinla([1, 2, 3])
    katalog.oyunu_kaldir(3)
    print("1) Katalog hazir:")
    for oyun in katalog.depo:
        print("  ", oyun)

    # Adim 2 (Oturum): yayindaki oyunlar icin oturum baslatilir
    print("\n2) Oturumlar baslatiliyor")
    oturum_servisi = OturumServisi(OturumDeposu(), katalog)
    oturum1 = oturum_servisi.oturum_baslat("standard", "efe", 1, cozunurluk="1080p")
    oturum2 = oturum_servisi.oturum_baslat("high_quality", "ali", 2, bit_hizi=50)
    print("  ", oturum1.tanit())
    print("  ", oturum2.tanit())
    print("   Acik oturum sayisi:", oturum_servisi.es_zamanli_oturum_sayisi())

    # Adim 3 (Oturum): sure eklenir, duraklatilip devam ettirilir ve bitirilir
    print("\n3) Oturumlar oynaniyor ve bitiriliyor")
    oturum_servisi.sure_ekle(oturum1.session_id, 45)
    oturum_servisi.oturum_duraklat(oturum1.session_id)
    print("   Oturum 1 durumu:", oturum1.status)
    oturum_servisi.oturum_surdur(oturum1.session_id)
    oturum_servisi.sure_ekle(oturum1.session_id, 30)
    oturum_servisi.sure_ekle(oturum2.session_id, 50)
    oturum_servisi.oturum_bitir(oturum1.session_id)
    oturum_servisi.oturum_bitir(oturum2.session_id)
    for oturum in (oturum1, oturum2):
        print(f"   {oturum.tanit()} -> {OturumServisi.para_formatla(oturum.maliyet_hesapla())}")
    print("   Acik oturum sayisi:", oturum_servisi.es_zamanli_oturum_sayisi())

    # Adim 4 (Oturum): kaldirilmis oyun icin oturum acilmaya calisilir
    print("\n4) Kaldirilmis oyun icin oturum deneniyor")
    try:
        oturum_servisi.oturum_baslat("standard", "efe", 3)
    except OturumHatasi as hata:
        print("   Oturum acilamadi:", hata)

    # Adim 5 (Katalog): oturumlar oynanma sayilarina yansidi
    print("\n5) En cok oynanan oyunlar")
    print(katalog.en_cok_oynananlar_raporu(3))


# Menuden secim alip ilgili islemi calistirir
def main():
    while True:
        menu_yaz()
        secim = input("Seciminiz: ").strip()
        if secim == "0":
            print("Gorusmek uzere!")
            break
        if secim in MODULLER:
            modul_calistir(secim)
        elif secim == "3":
            entegrasyon_senaryosu()
        else:
            print("Gecersiz secim, tekrar deneyin.")


if __name__ == "__main__":
    main()

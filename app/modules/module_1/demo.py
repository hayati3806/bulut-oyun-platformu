from app.modules.module_1 import (
    SinglePlayerGame, MultiplayerGame, VirtualRealityGame,
    KatalogServisi, OyunDeposu, KatalogHatasi,
)


# Katalog modülünü tek başına çalıştıran örnek senaryo
def katalog_demosunu_calistir():
    print("=== OYUN KATALOG MODÜLÜ DEMOSU ===\n")
    servis = KatalogServisi(OyunDeposu())

    print("1) Oyunlar kataloğa ekleniyor")
    servis.oyun_ekle(SinglePlayerGame(1, "Space Race", "aksiyon", "basic", 12))
    servis.oyun_ekle(MultiplayerGame(2, "Arena Clash", "aksiyon", "premium", 64))
    servis.oyun_ekle(VirtualRealityGame(3, "Deep Ocean VR", "macera", "family", "Meta Quest 3"))
    servis.oyun_olustur("tek", game_id=4, title="Puzzle Tower", genre="bulmaca", min_tier="basic", bolum_sayisi=40)
    for oyun in servis.depo:
        print("  ", oyun)

    print("\n2) Çok biçimlilik: her oyun kendini kendi türüne göre tanıtıyor")
    for satir in servis.katalog_ozeti():
        print("  ", satir)

    print("\n3) Oyunlar yayına alınıyor, biri bakıma alınıyor")
    basarisiz = servis.toplu_yayinla([1, 2, 3, 4])
    print("   Yayına alınamayanlar:", basarisiz or "yok")
    servis.oyunu_bakima_al(4)
    print("   Puzzle Tower durumu:", servis.oyun_getir(4).status)

    print("\n4) Oynanma kayıtları (oturum bitişleri simülasyonu)")
    for game_id in (2, 2, 2, 1, 3, 2, 1):
        servis.oynanma_kaydet(game_id)
    print(servis.en_cok_oynananlar_raporu(3))

    print("\n5) Arama ve listeleme")
    print("   'ar' geçenler:", [oyun.title for oyun in servis.basliga_gore_ara("ar")])
    print("   Aksiyon (yayında):", [oyun.title for oyun in servis.ture_gore_listele("aksiyon", sadece_yayindakiler=True)])
    print("   Basic paketle oynanabilenler:", [oyun.title for oyun in servis.pakete_uygun_oyunlar("basic")])
    print("   Tür istatistikleri:", servis.tur_istatistikleri())
    print("   Gereken internet hızları (Mbps):", servis.bant_genisligi_raporu())

    print("\n6) Oyuncu puanları ve öneriler")
    for game_id, puan in ((1, 5), (1, 4), (2, 3), (3, 5), (2, 4)):
        servis.oyun_puanla(game_id, puan)
    for oyun in servis.en_yuksek_puanlilar(sinir=3):
        print(f"   {oyun.title}: {oyun.ortalama_puan} puan ({oyun.puan_sayisi} oy)")
    print("   Premium paketli aksiyon sevene öneriler:", [oyun.title for oyun in servis.oner("premium", "aksiyon")])
    print("   Tahmini oturum süreleri (dk):", servis.oturum_suresi_raporu())
    print("   Durum raporu:", servis.durum_raporu())

    print("\n7) Güncelleme ve değişiklik geçmişi")
    servis.oyun_guncelle(1, title="Space Race Deluxe", bolum_sayisi=15)
    print("  ", servis.oyun_getir(1).tanit())
    for girdi in servis.degisiklik_gecmisi(1):
        print(f"   {girdi['alan']}: {girdi['eski']} -> {girdi['yeni']}")

    print("\n7b) Öne çıkanlar ve gelişmiş arama")
    servis.one_cikar(2)
    servis.one_cikar(1)
    print("   Öne çıkanlar:", [oyun.title for oyun in servis.one_cikanlar()])
    print("   Aksiyon, en az 4 puan:", [oyun.title for oyun in servis.gelismis_arama(genre="aksiyon", en_dusuk_puan=4)])
    print(servis.katalog_raporu())

    print("\n8) Hata yönetimi: geçersiz işlemler program çökmeden yakalanıyor")
    servis.oyunu_kaldir(3)
    denemeler = [
        ("Kaldırılmış oyunu yayına alma", lambda: servis.oyun_yayinla(3)),
        ("Bakımdaki oyunu oynama", lambda: servis.oynanma_kaydet(4)),
        ("Boş başlıklı oyun ekleme", lambda: servis.oyun_ekle(SinglePlayerGame(5, "", "aksiyon", "basic", 3))),
        ("Aynı ID ile oyun ekleme", lambda: servis.oyun_ekle(SinglePlayerGame(1, "Kopya", "aksiyon", "basic", 3))),
        ("Olmayan oyunu bulma", lambda: servis.oyun_getir(99)),
        ("Geçersiz puan verme", lambda: servis.oyun_puanla(1, 10)),
    ]
    for etiket, islem in denemeler:
        try:
            islem()
        except KatalogHatasi as hata:
            print(f"   {etiket}: {type(hata).__name__} -> {hata}")

    print("\n9) Oturum modülünün kullanacağı kontrol")
    for game_id in (1, 3, 4, 99):
        print(f"   {game_id} numaralı oyun yayında mı? {servis.yayinda_mi(game_id)}")


if __name__ == "__main__":
    katalog_demosunu_calistir()

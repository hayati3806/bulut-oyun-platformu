import json

from .base import GameBase, KatalogHatasi, GecersizOyunVerisiHatasi, GecersizDurumHatasi


# Tek kişilik, bölümlerden oluşan oyunları temsil eder
class SinglePlayerGame(GameBase):
    EN_FAZLA_BOLUM = 500

    # Tek oyunculu oyunu bölüm sayısıyla birlikte oluşturur
    def __init__(self, game_id, title, genre, min_tier, bolum_sayisi):
        super().__init__(game_id, title, genre, min_tier)
        self.bolum_sayisi = bolum_sayisi

    # Oyundaki bölüm sayısını döndürür
    @property
    def bolum_sayisi(self):
        return self._bolum_sayisi

    # Bölüm sayısının 1 ile üst sınır arasında olmasını sağlar
    @bolum_sayisi.setter
    def bolum_sayisi(self, deger):
        deger = self.pozitif_tamsayi_dogrula(deger, "Bölüm sayısı")
        if deger > self.EN_FAZLA_BOLUM:
            raise GecersizOyunVerisiHatasi(f"Bölüm sayısı en fazla {self.EN_FAZLA_BOLUM} olabilir")
        self._bolum_sayisi = deger

    # Oyunun tür adını döndürür
    def oyun_turu(self):
        return "Tek oyunculu"

    # Oyunu bölüm sayısıyla tanıtır
    def tanit(self):
        return f"{self.title}: {self.bolum_sayisi} bölümlük tek oyunculu {self.genre} oyunu"

    # Tek oyunculu oyunlar sabit ve düşük bant genişliği ister
    def gereken_bant_genisligi(self):
        return 15

    # Bölüm sayısı arttıkça oturumlar uzar, en fazla 90 dakika
    def tahmini_oturum_suresi(self):
        return min(90, 30 + self.bolum_sayisi)

    # Verilen bölümün oyundaki ilerleme yüzdesini döndürür
    def ilerleme_yuzdesi(self, bolum):
        bolum = self.pozitif_tamsayi_dogrula(bolum, "Bölüm")
        if bolum > self.bolum_sayisi:
            raise GecersizOyunVerisiHatasi(f"Oyunda {self.bolum_sayisi} bölüm var")
        return round(bolum / self.bolum_sayisi * 100, 1)

    # Ortak bilgilere bölüm sayısını ekleyerek sözlük döndürür
    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["bolum_sayisi"] = self.bolum_sayisi
        return veri


# Birden fazla oyuncunun birlikte oynadığı oyunları temsil eder
class MultiplayerGame(GameBase):
    EN_AZ_OYUNCU = 2
    OYUNCU_UST_SINIRI = 1000

    # Çok oyunculu oyunu en fazla oyuncu sayısıyla birlikte oluşturur
    def __init__(self, game_id, title, genre, min_tier, en_fazla_oyuncu):
        super().__init__(game_id, title, genre, min_tier)
        self.en_fazla_oyuncu = en_fazla_oyuncu

    # Bir oyundaki en fazla oyuncu sayısını döndürür
    @property
    def en_fazla_oyuncu(self):
        return self._en_fazla_oyuncu

    # Oyuncu sayısının alt ve üst sınır arasında olmasını sağlar
    @en_fazla_oyuncu.setter
    def en_fazla_oyuncu(self, deger):
        deger = self.pozitif_tamsayi_dogrula(deger, "En fazla oyuncu")
        if not self.EN_AZ_OYUNCU <= deger <= self.OYUNCU_UST_SINIRI:
            raise GecersizOyunVerisiHatasi(f"Oyuncu sayısı {self.EN_AZ_OYUNCU}-{self.OYUNCU_UST_SINIRI} arasında olmalı")
        self._en_fazla_oyuncu = deger

    # Oyunun tür adını döndürür
    def oyun_turu(self):
        return "Çok oyunculu"

    # Oyunu oyuncu kapasitesiyle tanıtır
    def tanit(self):
        return f"{self.title}: en fazla {self.en_fazla_oyuncu} kişilik çok oyunculu {self.genre} oyunu"

    # Oyuncu sayısı arttıkça gereken bant genişliği de artar
    def gereken_bant_genisligi(self):
        return 20 + self.en_fazla_oyuncu // 10

    # Kalabalık maçlar daha kısa sürer
    def tahmini_oturum_suresi(self):
        return 25 if self.en_fazla_oyuncu >= 50 else 35

    # Odada belirtilen oyuncu sayısına yer olup olmadığını döndürür
    def yer_var_mi(self, mevcut_oyuncu):
        mevcut_oyuncu = self.negatif_olmayan_tamsayi_dogrula(mevcut_oyuncu, "Mevcut oyuncu")
        return mevcut_oyuncu < self.en_fazla_oyuncu

    # Ortak bilgilere en fazla oyuncu sayısını ekleyerek sözlük döndürür
    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["en_fazla_oyuncu"] = self.en_fazla_oyuncu
        return veri


# Sanal gerçeklik gözlüğü gerektiren oyunları temsil eder
class VirtualRealityGame(GameBase):

    # VR oyununu gerekli gözlük modeliyle birlikte oluşturur
    def __init__(self, game_id, title, genre, min_tier, gerekli_gozluk):
        super().__init__(game_id, title, genre, min_tier)
        self.gerekli_gozluk = gerekli_gozluk

    # Oyun için gereken VR gözlüğünü döndürür
    @property
    def gerekli_gozluk(self):
        return self._gerekli_gozluk

    # Gözlük adının boş olmamasını sağlar
    @gerekli_gozluk.setter
    def gerekli_gozluk(self, deger):
        self._gerekli_gozluk = self.metni_temizle(deger, "VR gözlük modeli")

    # Oyunun tür adını döndürür
    def oyun_turu(self):
        return "Sanal gerçeklik"

    # Oyunu gereken gözlükle tanıtır
    def tanit(self):
        return f"{self.title}: {self.gerekli_gozluk} gerektiren VR {self.genre} oyunu"

    # VR görüntü akışı en yüksek bant genişliğini ister
    def gereken_bant_genisligi(self):
        return 50

    # Göz yorgunluğu nedeniyle VR oturumları kısa tutulur
    def tahmini_oturum_suresi(self):
        return 20

    # Oyuncunun gözlüğünün bu oyunla uyumlu olup olmadığını döndürür
    def uyumlu_mu(self, gozluk):
        return self.metni_temizle(gozluk, "Gözlük").lower() == self.gerekli_gozluk.lower()

    # Ortak bilgilere gözlük modelini ekleyerek sözlük döndürür
    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["gerekli_gozluk"] = self.gerekli_gozluk
        return veri


# Katalogdaki iş kurallarını yöneten servis sınıfı
class KatalogServisi:
    OYUN_SINIFLARI = {
        "tek": SinglePlayerGame,
        "coklu": MultiplayerGame,
        "vr": VirtualRealityGame,
    }
    EN_FAZLA_ONE_CIKAN = 5
    GUNCELLENEBILIR_ALANLAR = ("title", "genre", "min_tier", "bolum_sayisi", "en_fazla_oyuncu", "gerekli_gozluk")

    # Servisi verilen depo ile oluşturur
    def __init__(self, depo):
        self._depo = depo
        self._one_cikan_idler = []
        self._gecmis = []

    # Servisin kullandığı depoyu döndürür
    @property
    def depo(self):
        return self._depo

    # Hazır oluşturulmuş bir oyunu kataloğa ekler
    def oyun_ekle(self, oyun):
        return self._depo.ekle(oyun)

    # Tür kısaltmasına göre doğru sınıftan oyun oluşturup kataloğa ekler, ID verilmezse otomatik atar
    def oyun_olustur(self, tur_kodu, **veri):
        oyun_sinifi = self.OYUN_SINIFLARI.get(tur_kodu)
        if oyun_sinifi is None:
            raise GecersizOyunVerisiHatasi(f"Bilinmeyen oyun türü: {tur_kodu}")
        veri.setdefault("game_id", self._depo.siradaki_id())
        return self.oyun_ekle(oyun_sinifi(**veri))

    # Kimlik numarasına göre oyunu döndürür
    def oyun_getir(self, game_id):
        return self._depo.id_ile_bul(game_id)

    # Oyunun verilen alanlarını günceller, kaldırılmış oyun güncellenemez
    def oyun_guncelle(self, game_id, **degisiklikler):
        oyun = self.oyun_getir(game_id)
        if oyun.status == "removed":
            raise GecersizDurumHatasi("Kaldırılmış oyun güncellenemez")
        for alan in degisiklikler:
            if alan not in self.GUNCELLENEBILIR_ALANLAR or not hasattr(oyun, alan):
                raise GecersizOyunVerisiHatasi(f"'{alan}' alanı bu oyunda güncellenemez")
        for alan, deger in degisiklikler.items():
            eski_deger = getattr(oyun, alan)
            setattr(oyun, alan, deger)
            self._gecmis.append({"game_id": game_id, "alan": alan, "eski": eski_deger, "yeni": getattr(oyun, alan)})
        return oyun

    # Oyunu yayına alır
    def oyun_yayinla(self, game_id):
        oyun = self.oyun_getir(game_id)
        oyun.yayinla()
        return oyun

    # Oyunu bakıma alır
    def oyunu_bakima_al(self, game_id):
        oyun = self.oyun_getir(game_id)
        oyun.bakima_al()
        return oyun

    # Oyunu katalogdan kaldırır
    def oyunu_kaldir(self, game_id):
        oyun = self.oyun_getir(game_id)
        oyun.kaldir()
        return oyun

    # Oyun katalogda varsa ve yayındaysa True döndürür (Oturum modülü kullanır)
    def yayinda_mi(self, game_id):
        if not self._depo.var_mi(game_id):
            return False
        return self._depo.id_ile_bul(game_id).oynanabilir_mi()

    # Oyunun bir kez oynandığını kaydeder (Oturum bitince çağrılır)
    def oynanma_kaydet(self, game_id):
        oyun = self.oyun_getir(game_id)
        oyun.oynanma_sayisini_artir()
        return oyun.play_count

    # Belirtilen türdeki oyunları, istenirse sadece yayındakileri listeler
    def ture_gore_listele(self, genre, sadece_yayindakiler=False):
        oyunlar = self._depo.ture_gore_filtrele(genre)
        if sadece_yayindakiler:
            oyunlar = [oyun for oyun in oyunlar if oyun.oynanabilir_mi()]
        return sorted(oyunlar, key=lambda oyun: oyun.title)

    # Başlığında verilen kelime geçen oyunları bulur (büyük-küçük harf duyarsız)
    def basliga_gore_ara(self, kelime):
        kelime = GameBase.metni_temizle(kelime, "Arama kelimesi").lower()
        return [oyun for oyun in self._depo.tumunu_getir() if kelime in oyun.title.lower()]

    # Verilen pakete sahip oyuncunun oynayabileceği yayındaki oyunları döndürür
    def pakete_uygun_oyunlar(self, paket):
        if paket not in GameBase.GECERLI_PAKETLER:
            raise GecersizOyunVerisiHatasi(f"Geçersiz paket: {paket}")
        izinli = GameBase.GECERLI_PAKETLER[: GameBase.GECERLI_PAKETLER.index(paket) + 1]
        return [oyun for oyun in self._depo.duruma_gore_filtrele("published") if oyun.min_tier in izinli]

    # En çok oynanan oyunları çoktan aza sıralı olarak döndürür
    def en_cok_oynananlar(self, sinir=5):
        sinir = GameBase.pozitif_tamsayi_dogrula(sinir, "Liste uzunluğu")
        oyunlar = sorted(self._depo.tumunu_getir(), key=lambda oyun: oyun.play_count, reverse=True)
        return oyunlar[:sinir]

    # En çok oynanan oyunlar raporunu satır satır metin olarak üretir
    def en_cok_oynananlar_raporu(self, sinir=5):
        satirlar = ["--- En Çok Oynanan Oyunlar ---"]
        for sira, oyun in enumerate(self.en_cok_oynananlar(sinir), start=1):
            satirlar.append(f"{sira}. {oyun.title} ({oyun.oyun_turu()}) - {oyun.play_count} kez")
        return "\n".join(satirlar)

    # Her türde kaç oyun olduğunu ve toplam oynanma sayısını hesaplar
    def tur_istatistikleri(self):
        istatistik = {}
        for oyun in self._depo.tumunu_getir():
            girdi = istatistik.setdefault(oyun.genre, {"oyun_sayisi": 0, "oynanma": 0})
            girdi["oyun_sayisi"] += 1
            girdi["oynanma"] += oyun.play_count
        return istatistik

    # Her oyunun kendi tanit() metoduyla tanıtıldığı katalog özetini döndürür
    def katalog_ozeti(self):
        return [oyun.tanit() for oyun in self._depo.tumunu_getir()]

    # Yayındaki oyunların türlerine göre gereken internet hızlarını döndürür
    def bant_genisligi_raporu(self):
        return {oyun.title: oyun.gereken_bant_genisligi() for oyun in self._depo.duruma_gore_filtrele("published")}

    # Katalogdaki bütün oyunları JSON dosyasına kaydeder
    def jsona_aktar(self, dosya_yolu):
        veri = [oyun.sozluge_cevir() for oyun in self._depo.tumunu_getir()]
        with open(dosya_yolu, "w", encoding="utf-8") as dosya:
            json.dump(veri, dosya, ensure_ascii=False, indent=2)
        return len(veri)

    # JSON dosyasındaki oyunları doğru sınıflardan oluşturup kataloğa ekler
    def jsondan_yukle(self, dosya_yolu):
        siniflar = {cls.__name__: cls for cls in self.OYUN_SINIFLARI.values()}
        try:
            with open(dosya_yolu, encoding="utf-8") as dosya:
                kayitlar = json.load(dosya)
        except (OSError, json.JSONDecodeError) as hata:
            raise GecersizOyunVerisiHatasi(f"Dosya okunamadı: {hata}") from hata
        eklenen = 0
        for kayit in kayitlar:
            oyun_sinifi = siniflar.get(kayit.get("sinif"))
            if oyun_sinifi is None:
                raise GecersizOyunVerisiHatasi(f"Bilinmeyen oyun sınıfı: {kayit.get('sinif')}")
            self.oyun_ekle(oyun_sinifi.sozlukten_olustur(kayit))
            eklenen += 1
        return eklenen

    # Birden fazla oyunu tek seferde yayına alır, alınamayanları hata mesajıyla döndürür
    def toplu_yayinla(self, oyun_idleri):
        basarisiz = {}
        for game_id in oyun_idleri:
            try:
                self.oyun_yayinla(game_id)
            except KatalogHatasi as hata:
                basarisiz[game_id] = str(hata)
        return basarisiz

    # Tür ve durum filtrelerini birlikte uygulayarak oyunları döndürür
    def oyunlari_filtrele(self, genre=None, status=None, oyun_sinifi=None):
        oyunlar = self._depo.tumunu_getir()
        if genre is not None:
            oyunlar = [oyun for oyun in oyunlar if oyun.genre == genre.strip().lower()]
        if status is not None:
            oyunlar = [oyun for oyun in oyunlar if oyun.status == status]
        if oyun_sinifi is not None:
            oyunlar = [oyun for oyun in oyunlar if isinstance(oyun, oyun_sinifi)]
        return oyunlar

    # Yayındaki oyuna oyuncu puanı ekler ve yeni ortalamayı döndürür
    def oyun_puanla(self, game_id, puan):
        oyun = self.oyun_getir(game_id)
        oyun.puan_ekle(puan)
        return oyun.ortalama_puan

    # En yüksek puan ortalamasına sahip oyunları döndürür
    def en_yuksek_puanlilar(self, sinir=3, en_az_puan_sayisi=1):
        sinir = GameBase.pozitif_tamsayi_dogrula(sinir, "Liste uzunluğu")
        oyunlar = [oyun for oyun in self._depo.tumunu_getir() if oyun.puan_sayisi >= en_az_puan_sayisi]
        oyunlar.sort(key=lambda oyun: (oyun.ortalama_puan, oyun.puan_sayisi), reverse=True)
        return oyunlar[:sinir]

    # Oyuncunun paketine ve sevdiği türe göre oyun önerir
    def oner(self, paket, sevilen_tur=None, sinir=3):
        oyunlar = self.pakete_uygun_oyunlar(paket)
        if sevilen_tur is not None:
            sevilen_tur = GameBase.metni_temizle(sevilen_tur, "Tür").lower()
        oyunlar.sort(key=lambda oyun: (oyun.genre != sevilen_tur, -oyun.ortalama_puan, -oyun.play_count))
        return oyunlar[:sinir]

    # Her durumda kaç oyun olduğunu döndürür
    def durum_raporu(self):
        return self._depo.durum_sayilari()

    # Yayındaki her oyunun tahmini oturum süresini kendi türüne göre hesaplar
    def oturum_suresi_raporu(self):
        return {oyun.title: oyun.tahmini_oturum_suresi() for oyun in self._depo.duruma_gore_filtrele("published")}

    # Yayında olup en fazla belirtilen sayıda oynanmış oyunları döndürür
    def az_oynananlar(self, en_fazla_oynanma=0):
        en_fazla_oynanma = GameBase.negatif_olmayan_tamsayi_dogrula(en_fazla_oynanma, "Oynanma sınırı")
        return [oyun for oyun in self._depo.duruma_gore_filtrele("published") if oyun.play_count <= en_fazla_oynanma]

    # Yayındaki bir oyunu öne çıkanlar listesine ekler
    def one_cikar(self, game_id):
        oyun = self.oyun_getir(game_id)
        if not oyun.oynanabilir_mi():
            raise GecersizDurumHatasi("Sadece yayındaki oyunlar öne çıkarılabilir")
        if game_id in self._one_cikan_idler:
            raise GecersizOyunVerisiHatasi(f"'{oyun.title}' zaten öne çıkanlarda")
        if len(self._one_cikan_idler) >= self.EN_FAZLA_ONE_CIKAN:
            raise GecersizOyunVerisiHatasi(f"En fazla {self.EN_FAZLA_ONE_CIKAN} oyun öne çıkarılabilir")
        self._one_cikan_idler.append(game_id)

    # Oyunu öne çıkanlar listesinden çıkarır
    def one_cikanlardan_cikar(self, game_id):
        if game_id not in self._one_cikan_idler:
            raise GecersizOyunVerisiHatasi(f"{game_id} numaralı oyun öne çıkanlarda değil")
        self._one_cikan_idler.remove(game_id)

    # Öne çıkanlardan hâlâ yayında olan oyunları ekleniş sırasıyla döndürür
    def one_cikanlar(self):
        return [oyun for oyun in self._depo.idlere_gore_bul(self._one_cikan_idler) if oyun.oynanabilir_mi()]

    # Güncelleme geçmişini, istenirse tek bir oyun için döndürür
    def degisiklik_gecmisi(self, game_id=None):
        if game_id is None:
            return list(self._gecmis)
        return [girdi for girdi in self._gecmis if girdi["game_id"] == game_id]

    # Kelime, tür, paket ve en düşük puan ölçütlerini birlikte uygulayarak arar
    def gelismis_arama(self, kelime=None, genre=None, paket=None, en_dusuk_puan=0, sadece_yayindakiler=True):
        oyunlar = self.pakete_uygun_oyunlar(paket) if paket is not None else self._depo.tumunu_getir()
        if sadece_yayindakiler:
            oyunlar = [oyun for oyun in oyunlar if oyun.oynanabilir_mi()]
        if kelime is not None:
            kelime = GameBase.metni_temizle(kelime, "Arama kelimesi").lower()
            oyunlar = [oyun for oyun in oyunlar if kelime in oyun.title.lower()]
        if genre is not None:
            genre = GameBase.metni_temizle(genre, "Tür").lower()
            oyunlar = [oyun for oyun in oyunlar if oyun.genre == genre]
        return [oyun for oyun in oyunlar if oyun.ortalama_puan >= en_dusuk_puan]

    # Kataloğun genel durumunu özetleyen çok satırlı raporu üretir
    def katalog_raporu(self):
        oyunlar = self._depo.tumunu_getir()
        satirlar = ["=== KATALOG RAPORU ===", f"Toplam oyun: {len(oyunlar)}"]
        for status, count in self.durum_raporu().items():
            satirlar.append(f"  {status}: {count}")
        istatistik = self.tur_istatistikleri()
        if istatistik:
            en_yogun = max(istatistik, key=lambda genre: istatistik[genre]["oynanma"])
            satirlar.append(f"En çok oynanan tür: {en_yogun} ({istatistik[en_yogun]['oynanma']} kez)")
        en_iyiler = self.en_yuksek_puanlilar(sinir=1)
        if en_iyiler:
            satirlar.append(f"En yüksek puanlı oyun: {en_iyiler[0].title} ({en_iyiler[0].ortalama_puan})")
        satirlar.append(f"Öne çıkan oyun sayısı: {len(self.one_cikanlar())}")
        return "\n".join(satirlar)

    # Kaldırılmış oyunu depodan tamamen siler, diğer durumdaki oyunlar silinemez
    def oyunu_sil(self, game_id):
        oyun = self.oyun_getir(game_id)
        if oyun.status != "removed":
            raise GecersizDurumHatasi("Sadece kaldırılmış oyunlar kalıcı olarak silinebilir")
        if game_id in self._one_cikan_idler:
            self._one_cikan_idler.remove(game_id)
        return self._depo.sil(game_id)

    # Belirtilen türde en çok oynanan oyunu döndürür, türde oyun yoksa None
    def turdeki_en_cok_oynanan(self, genre):
        oyunlar = self._depo.ture_gore_filtrele(genre)
        return max(oyunlar, key=lambda oyun: oyun.play_count, default=None)

    # Oyunların çok biçimli tanıtımlarını tür adına göre gruplar
    def ture_gore_tanitimlar(self):
        gruplar = {}
        for oyun in self._depo.basliga_gore_sirala():
            gruplar.setdefault(oyun.oyun_turu(), []).append(oyun.tanit())
        return gruplar

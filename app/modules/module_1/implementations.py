from .base import GameBase, GecersizOyunVerisiHatasi, GecersizDurumHatasi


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
    GUNCELLENEBILIR_ALANLAR = ("title", "genre", "min_tier", "bolum_sayisi", "en_fazla_oyuncu", "gerekli_gozluk")

    # Servisi verilen depo ile oluşturur
    def __init__(self, depo):
        self._depo = depo

    # Servisin kullandığı depoyu döndürür
    @property
    def depo(self):
        return self._depo

    # Hazır oluşturulmuş bir oyunu kataloğa ekler
    def oyun_ekle(self, oyun):
        return self._depo.ekle(oyun)

    # Tür kısaltmasına göre doğru sınıftan oyun oluşturup kataloğa ekler
    def oyun_olustur(self, tur_kodu, **veri):
        oyun_sinifi = self.OYUN_SINIFLARI.get(tur_kodu)
        if oyun_sinifi is None:
            raise GecersizOyunVerisiHatasi(f"Bilinmeyen oyun türü: {tur_kodu}")
        return self.oyun_ekle(oyun_sinifi(**veri))

    # Kimlik numarasına göre oyunu döndürür
    def oyun_getir(self, game_id):
        return self._depo.id_ile_bul(game_id)

    # Oyunun verilen alanlarını günceller, kaldırılmış oyun güncellenemez
    def oyun_guncelle(self, game_id, **degisiklikler):
        oyun = self.oyun_getir(game_id)
        if oyun.status == "removed":
            raise GecersizDurumHatasi("Kaldırılmış oyun güncellenemez")
        for alan, deger in degisiklikler.items():
            if alan not in self.GUNCELLENEBILIR_ALANLAR or not hasattr(oyun, alan):
                raise GecersizOyunVerisiHatasi(f"'{alan}' alanı bu oyunda güncellenemez")
            setattr(oyun, alan, deger)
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

from .base import GameBase, GecersizOyunVerisiHatasi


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

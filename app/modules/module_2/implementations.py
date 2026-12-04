from .base import (
    GameSessionBase,
    GecersizOturumVerisiHatasi,
    GecersizOturumDurumuHatasi,
)


# Normal kalitede yayin yapan oturum
class StandardSession(GameSessionBase):
    DAKIKA_UCRETI = 0.05
    GECERLI_COZUNURLUKLER = ["480p", "720p", "1080p"]

    def __init__(self, session_id, player_id, game_id, cozunurluk="720p", duration_minutes=0, status="queued"):
        super().__init__(session_id, player_id, game_id, duration_minutes, status)
        self.cozunurluk = cozunurluk

    @property
    def cozunurluk(self):
        return self._cozunurluk

    @cozunurluk.setter
    def cozunurluk(self, deger):
        if deger not in self.GECERLI_COZUNURLUKLER:
            raise GecersizOturumVerisiHatasi(f"Desteklenmeyen cozunurluk: {deger}")
        self._cozunurluk = deger

    # 1080p biraz daha pahali, 480p biraz daha ucuz
    def maliyet_hesapla(self):
        carpan = self.cozunurluk_carpani(self.cozunurluk)
        return round(self.duration_minutes * self.DAKIKA_UCRETI * carpan, 2)

    def tanit(self):
        return f"Standart oturum #{self.session_id} - {self.cozunurluk}, {self.duration_minutes} dk"

    def tur_adi(self):
        return "standard"

    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["cozunurluk"] = self.cozunurluk
        return veri

    @classmethod
    def hd_olustur(cls, session_id, player_id, game_id):
        return cls(session_id, player_id, game_id, cozunurluk="1080p")

    @staticmethod
    def cozunurluk_carpani(cozunurluk):
        if cozunurluk == "1080p":
            return 1.2
        if cozunurluk == "480p":
            return 0.8
        return 1.0


# Yuksek bit hiziyla yuksek kalitede yayin yapan oturum
class HighQualitySession(GameSessionBase):
    DAKIKA_UCRETI = 0.12
    TEMEL_BIT_HIZI = 20
    BIT_HIZI_FARK_UCRETI = 0.002
    MIN_BIT_HIZI = 10
    MAX_BIT_HIZI = 100

    def __init__(self, session_id, player_id, game_id, bit_hizi=30, duration_minutes=0, status="queued"):
        super().__init__(session_id, player_id, game_id, duration_minutes, status)
        self.bit_hizi = bit_hizi

    @property
    def bit_hizi(self):
        return self._bit_hizi

    @bit_hizi.setter
    def bit_hizi(self, deger):
        if not isinstance(deger, (int, float)) or isinstance(deger, bool):
            raise GecersizOturumVerisiHatasi("Bit hizi sayi olmali.")
        if deger < self.MIN_BIT_HIZI or deger > self.MAX_BIT_HIZI:
            raise GecersizOturumVerisiHatasi(
                f"Bit hizi {self.MIN_BIT_HIZI}-{self.MAX_BIT_HIZI} Mbps arasinda olmali."
            )
        self._bit_hizi = deger

    # Temel ucrete ek olarak 20 Mbps ustundeki her Mbps icin fark alinir
    def maliyet_hesapla(self):
        temel = self.duration_minutes * self.DAKIKA_UCRETI
        fark = self.duration_minutes * self.bit_hizi_farki(self.bit_hizi) * self.BIT_HIZI_FARK_UCRETI
        return round(temel + fark, 2)

    def tanit(self):
        return f"Yuksek kalite oturum #{self.session_id} - {self.bit_hizi} Mbps, {self.duration_minutes} dk"

    def tur_adi(self):
        return "high_quality"

    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["bit_hizi"] = self.bit_hizi
        return veri

    # Oturum devam ederken bit hizini degistirmeye yarar
    def bit_hizi_degistir(self, yeni_hiz):
        if self.bitti_mi():
            raise GecersizOturumDurumuHatasi("Bitmis oturumun bit hizi degistirilemez.")
        self.bit_hizi = yeni_hiz

    @classmethod
    def ultra_olustur(cls, session_id, player_id, game_id):
        return cls(session_id, player_id, game_id, bit_hizi=cls.MAX_BIT_HIZI)

    @staticmethod
    def bit_hizi_farki(bit_hizi):
        fark = bit_hizi - HighQualitySession.TEMEL_BIT_HIZI
        return fark if fark > 0 else 0


# Rekabetci oyunlar icin dusuk gecikmeli oturum
class LowLatencySession(GameSessionBase):
    DAKIKA_UCRETI = 0.08
    MIN_GECIKME = 5
    MAX_GECIKME = 100

    def __init__(self, session_id, player_id, game_id, gecikme_hedefi_ms=40, duration_minutes=0, status="queued"):
        super().__init__(session_id, player_id, game_id, duration_minutes, status)
        self.gecikme_hedefi_ms = gecikme_hedefi_ms

    @property
    def gecikme_hedefi_ms(self):
        return self._gecikme_hedefi_ms

    @gecikme_hedefi_ms.setter
    def gecikme_hedefi_ms(self, deger):
        if not isinstance(deger, int) or isinstance(deger, bool):
            raise GecersizOturumVerisiHatasi("Gecikme hedefi tam sayi olmali.")
        if deger < self.MIN_GECIKME or deger > self.MAX_GECIKME:
            raise GecersizOturumVerisiHatasi(
                f"Gecikme hedefi {self.MIN_GECIKME}-{self.MAX_GECIKME} ms arasinda olmali."
            )
        self._gecikme_hedefi_ms = deger

    # Gecikme hedefi dustukce dakika basina ek ucret artar
    def maliyet_hesapla(self):
        temel = self.duration_minutes * self.DAKIKA_UCRETI
        ek = self.duration_minutes * self.gecikme_ek_ucreti(self.gecikme_hedefi_ms)
        return round(temel + ek, 2)

    def tanit(self):
        return f"Dusuk gecikme oturum #{self.session_id} - hedef {self.gecikme_hedefi_ms} ms, {self.duration_minutes} dk"

    def tur_adi(self):
        return "low_latency"

    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["gecikme_hedefi_ms"] = self.gecikme_hedefi_ms
        return veri

    def rekabetci_mi(self):
        return self.gecikme_hedefi_ms <= 20

    @classmethod
    def espor_olustur(cls, session_id, player_id, game_id):
        return cls(session_id, player_id, game_id, gecikme_hedefi_ms=10)

    @staticmethod
    def gecikme_ek_ucreti(gecikme):
        if gecikme <= 20:
            return 0.05
        if gecikme <= 50:
            return 0.02
        return 0.0

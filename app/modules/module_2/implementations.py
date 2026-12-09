from .base import (
    GameSessionBase,
    OturumHatasi,
    GecersizOturumVerisiHatasi,
    GecersizOturumDurumuHatasi,
    EsZamanliOturumHatasi,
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
        return round(self.duration_minutes * self.DAKIKA_UCRETI * carpan + self.uzun_sure_ek_ucreti(), 2)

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
        return round(temel + fark + self.uzun_sure_ek_ucreti(), 2)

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
        return round(temel + ek + self.uzun_sure_ek_ucreti(), 2)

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


# Telefondan oynanan, dusuk cozunurluklu ucuz oturum
class MobileSession(GameSessionBase):
    DAKIKA_UCRETI = 0.03
    MOBIL_VERI_UCRETI = 0.01
    GECERLI_CIHAZLAR = ["android", "ios"]

    def __init__(self, session_id, player_id, game_id, cihaz="android", mobil_veri=False, duration_minutes=0, status="queued"):
        super().__init__(session_id, player_id, game_id, duration_minutes, status)
        self.cihaz = cihaz
        self.mobil_veri = mobil_veri

    @property
    def cihaz(self):
        return self._cihaz

    @cihaz.setter
    def cihaz(self, deger):
        if deger not in self.GECERLI_CIHAZLAR:
            raise GecersizOturumVerisiHatasi(f"Desteklenmeyen cihaz: {deger}")
        self._cihaz = deger

    @property
    def mobil_veri(self):
        return self._mobil_veri

    @mobil_veri.setter
    def mobil_veri(self, deger):
        if not isinstance(deger, bool):
            raise GecersizOturumVerisiHatasi("Mobil veri bilgisi True ya da False olmali.")
        self._mobil_veri = deger

    # Mobil veriyle oynaniyorsa dakika basina ek ucret alinir
    def maliyet_hesapla(self):
        ucret = self.DAKIKA_UCRETI
        if self.mobil_veri:
            ucret += self.MOBIL_VERI_UCRETI
        return round(self.duration_minutes * ucret + self.uzun_sure_ek_ucreti(), 2)

    def tanit(self):
        baglanti = "mobil veri" if self.mobil_veri else "wifi"
        return f"Mobil oturum #{self.session_id} - {self.cihaz}, {baglanti}, {self.duration_minutes} dk"

    def tur_adi(self):
        return "mobile"

    def sozluge_cevir(self):
        veri = super().sozluge_cevir()
        veri["cihaz"] = self.cihaz
        veri["mobil_veri"] = self.mobil_veri
        return veri

    @classmethod
    def ios_olustur(cls, session_id, player_id, game_id):
        return cls(session_id, player_id, game_id, cihaz="ios")

    @staticmethod
    def cihaz_destekleniyor_mu(cihaz):
        return cihaz in MobileSession.GECERLI_CIHAZLAR


# Oturumlarla ilgili butun islemleri yoneten servis
class OturumServisi:
    OTURUM_TURLERI = {
        "standard": StandardSession,
        "high_quality": HighQualitySession,
        "low_latency": LowLatencySession,
        "mobile": MobileSession,
    }
    MAX_ES_ZAMANLI = 3

    def __init__(self, depo, katalog_servisi, tek_oturum_modu=False):
        self._depo = depo
        self._katalog = katalog_servisi
        self.tek_oturum_modu = tek_oturum_modu

    # Katalogda yayinda olan oyun icin yeni oturum acar ve baslatir
    def oturum_baslat(self, tur, player_id, game_id, **ek_ozellikler):
        if tur not in self.OTURUM_TURLERI:
            raise GecersizOturumVerisiHatasi(f"Bilinmeyen oturum turu: {tur}")
        if not self._katalog.yayinda_mi(game_id):
            raise OturumHatasi(f"{game_id} numarali oyun yayinda degil, oturum baslatilamaz.")
        limit = 1 if self.tek_oturum_modu else self.MAX_ES_ZAMANLI
        if self.es_zamanli_oturum_sayisi(player_id) >= limit:
            raise EsZamanliOturumHatasi(f"{player_id} ayni anda en fazla {limit} oturum acabilir.")

        sinif = self.OTURUM_TURLERI[tur]
        oturum = sinif(self._depo.yeni_id(), player_id, game_id, **ek_ozellikler)
        oturum.baslat()
        self._depo.ekle(oturum)
        return oturum

    def _oturumu_getir(self, session_id):
        oturum = self._depo.id_ile_bul(session_id)
        if oturum is None:
            raise OturumHatasi(f"{session_id} numarali oturum bulunamadi.")
        return oturum

    def oturum_duraklat(self, session_id):
        oturum = self._oturumu_getir(session_id)
        oturum.duraklat()
        return oturum

    def oturum_surdur(self, session_id):
        oturum = self._oturumu_getir(session_id)
        oturum.devam_et()
        return oturum

    # Oturumu bitirir ve katalogdaki oynanma sayisini arttirir
    def oturum_bitir(self, session_id):
        oturum = self._oturumu_getir(session_id)
        oturum.bitir()
        self._katalog.oynanma_kaydet(oturum.game_id)
        return oturum

    def sure_ekle(self, session_id, dakika):
        oturum = self._oturumu_getir(session_id)
        oturum.sure_ekle(dakika)
        return oturum

    def maliyet_hesapla(self, session_id):
        return self._oturumu_getir(session_id).maliyet_hesapla()

    # Bir oyuncunun tum oturumlarinin toplam maliyeti
    def oyuncu_toplam_maliyet(self, player_id):
        toplam = 0
        for oturum in self._depo.oyuncuya_gore(player_id):
            toplam += oturum.maliyet_hesapla()
        return round(toplam, 2)

    def oyuncu_gecmisi(self, player_id):
        oturumlar = self._depo.oyuncuya_gore(player_id)
        return sorted(oturumlar, key=lambda o: o.session_id)

    def oyuncu_toplam_sure(self, player_id):
        return sum(o.duration_minutes for o in self._depo.oyuncuya_gore(player_id))

    # player_id verilirse sadece o oyuncunun aktif oturumlarini sayar
    def es_zamanli_oturum_sayisi(self, player_id=None):
        sayi = 0
        for oturum in self._depo.tumu():
            if not oturum.aktif_mi():
                continue
            if player_id is None or oturum.player_id == player_id:
                sayi += 1
        return sayi

    def aktif_oturumlar(self):
        return [o for o in self._depo.tumu() if o.aktif_mi()]

    # Her oturumun kendi tanit metodu cagrilir
    def tum_oturumlari_tanit(self):
        return [oturum.tanit() for oturum in self._depo.tumu()]

    # Her oturum kendi turune gore maliyet hesaplar
    def maliyet_raporu(self):
        rapor = {}
        for oturum in self._depo.tumu():
            rapor[oturum.session_id] = oturum.maliyet_hesapla()
        return rapor

    def toplam_gelir(self):
        return round(sum(self.maliyet_raporu().values()), 2)

    def en_pahali_oturum(self):
        oturumlar = self._depo.tumu()
        if len(oturumlar) == 0:
            return None
        return max(oturumlar, key=lambda o: o.maliyet_hesapla())

    # Turlere gore kac oturum oldugunu sayar
    def tur_dagilimi(self):
        dagilim = {}
        for oturum in self._depo.tumu():
            tur = oturum.tur_adi()
            dagilim[tur] = dagilim.get(tur, 0) + 1
        return dagilim

    # Oyuncunun acik kalan tum oturumlarini kapatir
    def oyuncunun_oturumlarini_bitir(self, player_id):
        bitenler = []
        for oturum in self._depo.oyuncuya_gore(player_id):
            if oturum.aktif_mi():
                self.oturum_bitir(oturum.session_id)
                bitenler.append(oturum)
        return bitenler

    def oturum_sil(self, session_id):
        oturum = self._oturumu_getir(session_id)
        if oturum.aktif_mi():
            raise GecersizOturumDurumuHatasi("Aktif oturum silinemez, once bitirilmeli.")
        self._depo.sil(session_id)

    @classmethod
    def desteklenen_turler(cls):
        return list(cls.OTURUM_TURLERI.keys())

    @classmethod
    def tur_sinifi(cls, tur):
        if tur not in cls.OTURUM_TURLERI:
            raise GecersizOturumVerisiHatasi(f"Bilinmeyen oturum turu: {tur}")
        return cls.OTURUM_TURLERI[tur]

    @staticmethod
    def para_formatla(tutar):
        return f"{tutar:.2f} TL"

    @staticmethod
    def sure_formatla(dakika):
        saat = int(dakika // 60)
        kalan = int(dakika % 60)
        return f"{saat} sa {kalan} dk"

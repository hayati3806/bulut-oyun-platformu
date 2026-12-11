import math
from abc import ABC, abstractmethod


# Oturum modulundeki tum hatalarin ust sinifi
class OturumHatasi(Exception):
    pass


# Oturum olusturulurken yanlis veri verilirse
class GecersizOturumVerisiHatasi(OturumHatasi):
    pass


# Izin verilmeyen bir durum gecisi yapilmaya calisilirsa
class GecersizOturumDurumuHatasi(OturumHatasi):
    pass


# Bir oyuncu ayni anda izin verilenden fazla oturum acmaya calisirsa
class EsZamanliOturumHatasi(OturumHatasi):
    pass


# Butun oturum turlerinin ortak soyut sinifi
class GameSessionBase(ABC):
    GECERLI_DURUMLAR = ["queued", "running", "paused", "finished"]
    IZINLI_GECISLER = {
        "queued": ["running"],
        "running": ["paused", "finished"],
        "paused": ["running", "finished"],
        "finished": [],
    }
    _olusturulan_sayisi = 0
    UCRETSIZ_SURE = 60
    SAATLIK_EK_UCRET = 0.5

    def __init__(self, session_id, player_id, game_id, duration_minutes=0, status="queued"):
        self.session_id = session_id
        self.player_id = player_id
        self.game_id = game_id
        self.duration_minutes = duration_minutes
        self.status = status
        GameSessionBase._olusturulan_sayisi += 1

    @property
    def session_id(self):
        return self._session_id

    @session_id.setter
    def session_id(self, deger):
        if not isinstance(deger, int) or isinstance(deger, bool):
            raise GecersizOturumVerisiHatasi("Oturum ID tam sayi olmali.")
        if deger <= 0:
            raise GecersizOturumVerisiHatasi("Oturum ID pozitif olmali.")
        self._session_id = deger

    @property
    def player_id(self):
        return self._player_id

    @player_id.setter
    def player_id(self, deger):
        if not isinstance(deger, str):
            raise GecersizOturumVerisiHatasi("Oyuncu ID metin olmali.")
        if deger.strip() == "":
            raise GecersizOturumVerisiHatasi("Oyuncu ID bos olamaz.")
        self._player_id = deger.strip()

    @property
    def game_id(self):
        return self._game_id

    @game_id.setter
    def game_id(self, deger):
        if not isinstance(deger, int) or isinstance(deger, bool):
            raise GecersizOturumVerisiHatasi("Oyun ID tam sayi olmali.")
        if deger <= 0:
            raise GecersizOturumVerisiHatasi("Oyun ID pozitif olmali.")
        self._game_id = deger

    @property
    def duration_minutes(self):
        return self._duration_minutes

    @duration_minutes.setter
    def duration_minutes(self, deger):
        if not isinstance(deger, (int, float)) or isinstance(deger, bool):
            raise GecersizOturumVerisiHatasi("Sure sayi olmali.")
        if deger < 0:
            raise GecersizOturumVerisiHatasi("Sure negatif olamaz.")
        self._duration_minutes = deger

    @property
    def status(self):
        return self._status

    # Ilk atamadan sonra sadece izin verilen gecislere izin verir
    @status.setter
    def status(self, deger):
        if not self.durum_gecerli_mi(deger):
            raise GecersizOturumDurumuHatasi(f"Gecersiz durum: {deger}")
        if hasattr(self, "_status") and not self.gecis_mumkun_mu(self._status, deger):
            raise GecersizOturumDurumuHatasi(f"{self._status} durumundan {deger} durumuna gecilemez.")
        self._status = deger

    # Her oturum turu kendi maliyetini kendisi hesaplar
    @abstractmethod
    def maliyet_hesapla(self):
        pass

    # Oturumu kisaca anlatan bir metin dondurur
    @abstractmethod
    def tanit(self):
        pass

    # Oturum turunun adini dondurur
    @abstractmethod
    def tur_adi(self):
        pass

    # Durumu kontrol ederek yeni duruma gecirir
    def _durum_degistir(self, yeni_durum):
        if not self.gecis_mumkun_mu(self.status, yeni_durum):
            raise GecersizOturumDurumuHatasi(
                f"{self.status} durumundan {yeni_durum} durumuna gecilemez."
            )
        self._status = yeni_durum

    # Sirada bekleyen oturumu calistirir
    def baslat(self):
        self._durum_degistir("running")

    # Calisan oturumu duraklatir
    def duraklat(self):
        self._durum_degistir("paused")

    # Duraklatilmis oturumu tekrar calistirir
    def devam_et(self):
        if self.status != "paused":
            raise GecersizOturumDurumuHatasi("Sadece duraklatilmis oturum devam ettirilebilir.")
        self._durum_degistir("running")

    # Oturumu tamamen bitirir
    def bitir(self):
        self._durum_degistir("finished")

    # Sadece calisan oturuma oynama suresi ekler
    def sure_ekle(self, dakika):
        if self.status != "running":
            raise GecersizOturumDurumuHatasi("Sure sadece calisan oturuma eklenebilir.")
        if not isinstance(dakika, (int, float)) or isinstance(dakika, bool) or dakika <= 0:
            raise GecersizOturumVerisiHatasi("Eklenecek sure pozitif sayi olmali.")
        self.duration_minutes = self.duration_minutes + dakika

    # 60 dakikayi gecen her baslamis saat icin ek ucret
    def uzun_sure_ek_ucreti(self):
        if self.duration_minutes <= self.UCRETSIZ_SURE:
            return 0
        fazla_saat = math.ceil((self.duration_minutes - self.UCRETSIZ_SURE) / 60)
        return fazla_saat * self.SAATLIK_EK_UCRET

    def aktif_mi(self):
        return self.status in ("running", "paused")

    def bitti_mi(self):
        return self.status == "finished"

    def saat_cinsinden_sure(self):
        return self.dakikayi_saate_cevir(self.duration_minutes)

    # Oturumu sozluk olarak dondurur
    def sozluge_cevir(self):
        return {
            "tur": self.tur_adi(),
            "session_id": self.session_id,
            "player_id": self.player_id,
            "game_id": self.game_id,
            "duration_minutes": self.duration_minutes,
            "status": self.status,
        }

    # Sozlukteki verilerden oturum nesnesi olusturur
    @classmethod
    def sozlukten_olustur(cls, veri):
        veri = dict(veri)
        veri.pop("tur", None)
        return cls(**veri)

    @classmethod
    def olusturulan_sayisi(cls):
        return GameSessionBase._olusturulan_sayisi

    @classmethod
    def sayaci_sifirla(cls):
        GameSessionBase._olusturulan_sayisi = 0

    @staticmethod
    def durum_gecerli_mi(durum):
        return durum in GameSessionBase.GECERLI_DURUMLAR

    @staticmethod
    def gecis_mumkun_mu(eski, yeni):
        return yeni in GameSessionBase.IZINLI_GECISLER.get(eski, [])

    @staticmethod
    def dakikayi_saate_cevir(dakika):
        return round(dakika / 60, 2)

    def __str__(self):
        return f"Oturum #{self.session_id} | oyuncu: {self.player_id} | oyun: {self.game_id} | durum: {self.status}"

    def __repr__(self):
        return f"{self.__class__.__name__}(session_id={self.session_id}, status='{self.status}')"

    def __eq__(self, diger):
        if not isinstance(diger, GameSessionBase):
            return False
        return self.session_id == diger.session_id

    def __hash__(self):
        return hash(self.session_id)

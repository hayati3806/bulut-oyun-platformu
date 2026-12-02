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


# Butun oturum turlerinin ortak soyut sinifi
class GameSessionBase(ABC):
    GECERLI_DURUMLAR = ["queued", "running", "paused", "finished"]

    def __init__(self, session_id, player_id, game_id, duration_minutes=0, status="queued"):
        self.session_id = session_id
        self.player_id = player_id
        self.game_id = game_id
        self.duration_minutes = duration_minutes
        self.status = status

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

    @status.setter
    def status(self, deger):
        if deger not in self.GECERLI_DURUMLAR:
            raise GecersizOturumDurumuHatasi(f"Gecersiz durum: {deger}")
        self._status = deger

    # Her oturum turu kendi maliyetini kendisi hesaplar
    @abstractmethod
    def maliyet_hesapla(self):
        pass

    # Oturumu kisaca anlatan bir metin dondurur
    @abstractmethod
    def tanit(self):
        pass

    def __str__(self):
        return f"Oturum #{self.session_id} | oyuncu: {self.player_id} | oyun: {self.game_id} | durum: {self.status}"

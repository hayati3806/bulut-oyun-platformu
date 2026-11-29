from abc import ABC, abstractmethod


# Katalog modülündeki bütün hataların temel sınıfı
class KatalogHatasi(Exception):
    pass


# Geçersiz oyun verisi girildiğinde fırlatılır
class GecersizOyunVerisiHatasi(KatalogHatasi):
    pass


# İzin verilmeyen durum geçişinde fırlatılır
class GecersizDurumHatasi(KatalogHatasi):
    pass


# Bütün oyun türlerinin ortak özelliklerini tutan soyut sınıf
class GameBase(ABC):
    GECERLI_DURUMLAR = ("draft", "published", "maintenance", "removed")
    GECERLI_PAKETLER = ("basic", "premium", "family")

    # Oyunu oluşturur, yeni oyun taslak ve sıfır oynanma ile başlar
    def __init__(self, game_id, title, genre, min_tier):
        self.game_id = game_id
        self.title = title
        self.genre = genre
        self.min_tier = min_tier
        self._play_count = 0
        self._status = "draft"

    # Oyunun kimlik numarasını döndürür
    @property
    def game_id(self):
        return self._game_id

    # Kimlik numarasının pozitif tam sayı olmasını sağlar
    @game_id.setter
    def game_id(self, deger):
        if not isinstance(deger, int) or deger <= 0:
            raise GecersizOyunVerisiHatasi("Oyun ID pozitif tam sayı olmalı")
        self._game_id = deger

    # Oyunun başlığını döndürür
    @property
    def title(self):
        return self._title

    # Başlığın boş olmayan bir metin olmasını sağlar
    @title.setter
    def title(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise GecersizOyunVerisiHatasi("Oyun başlığı boş olamaz")
        self._title = deger.strip()

    # Oyunun türünü döndürür
    @property
    def genre(self):
        return self._genre

    # Türün boş olmamasını sağlar ve küçük harfle saklar
    @genre.setter
    def genre(self, deger):
        if not isinstance(deger, str) or not deger.strip():
            raise GecersizOyunVerisiHatasi("Oyun türü boş olamaz")
        self._genre = deger.strip().lower()

    # Oyunu oynamak için gereken en düşük paketi döndürür
    @property
    def min_tier(self):
        return self._min_tier

    # Paketin geçerli paketlerden biri olmasını sağlar
    @min_tier.setter
    def min_tier(self, deger):
        if deger not in self.GECERLI_PAKETLER:
            raise GecersizOyunVerisiHatasi(f"Paket şunlardan biri olmalı: {', '.join(self.GECERLI_PAKETLER)}")
        self._min_tier = deger

    # Oyunun kaç kez oynandığını döndürür
    @property
    def play_count(self):
        return self._play_count

    # Oyunun güncel durumunu döndürür
    @property
    def status(self):
        return self._status

    # Oyunu kendi türüne göre tanıtan metni döndürür
    @abstractmethod
    def tanit(self):
        pass

    # Oyunun tür adını döndürür
    @abstractmethod
    def oyun_turu(self):
        pass

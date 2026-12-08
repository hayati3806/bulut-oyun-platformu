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
    IZINLI_GECISLER = {
        "draft": ("published", "removed"),
        "published": ("maintenance", "removed"),
        "maintenance": ("published", "removed"),
        "removed": (),
    }
    EN_DUSUK_PUAN = 1
    EN_YUKSEK_PUAN = 5
    _olusturulan_sayisi = 0

    # Oyunu oluşturur, yeni oyun taslak ve sıfır oynanma ile başlar
    def __init__(self, game_id, title, genre, min_tier):
        self.game_id = game_id
        self.title = title
        self.genre = genre
        self.min_tier = min_tier
        self._play_count = 0
        self._status = "draft"
        self._puanlar = []
        GameBase._olusturulan_sayisi += 1

    # Oyunun kimlik numarasını döndürür
    @property
    def game_id(self):
        return self._game_id

    # Kimlik numarasının pozitif tam sayı olmasını sağlar
    @game_id.setter
    def game_id(self, deger):
        self._game_id = self.pozitif_tamsayi_dogrula(deger, "Oyun ID")

    # Oyunun başlığını döndürür
    @property
    def title(self):
        return self._title

    # Başlığın boş olmayan bir metin olmasını sağlar
    @title.setter
    def title(self, deger):
        self._title = self.metni_temizle(deger, "Oyun başlığı")

    # Oyunun türünü döndürür
    @property
    def genre(self):
        return self._genre

    # Türün boş olmamasını sağlar ve küçük harfle saklar
    @genre.setter
    def genre(self, deger):
        self._genre = self.metni_temizle(deger, "Oyun türü").lower()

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

    # Oyuncuların verdiği puanların ortalamasını döndürür, puan yoksa 0
    @property
    def ortalama_puan(self):
        if not self._puanlar:
            return 0.0
        return round(sum(self._puanlar) / len(self._puanlar), 2)

    # Oyuna verilen puan sayısını döndürür
    @property
    def puan_sayisi(self):
        return len(self._puanlar)

    # Durumu kurallara uygunsa değiştirir, değilse hata fırlatır
    def _durum_degistir(self, yeni_durum):
        if yeni_durum not in self.IZINLI_GECISLER[self._status]:
            raise GecersizDurumHatasi(f"'{self._status}' durumundan '{yeni_durum}' durumuna geçilemez")
        self._status = yeni_durum

    # Oyunu yayına alır
    def yayinla(self):
        self._durum_degistir("published")

    # Oyunu bakıma alır
    def bakima_al(self):
        self._durum_degistir("maintenance")

    # Oyunu katalogdan kaldırır
    def kaldir(self):
        self._durum_degistir("removed")

    # Oyunun şu an oynanabilir olup olmadığını döndürür
    def oynanabilir_mi(self):
        return self._status == "published"

    # Oyunun oynanma sayısını bir artırır, sadece yayındaki oyun oynanabilir
    def oynanma_sayisini_artir(self):
        if not self.oynanabilir_mi():
            raise GecersizDurumHatasi(f"'{self.title}' yayında değil, oynanamaz")
        self._play_count += 1

    # Yayındaki oyuna 1-5 arası puan ekler
    def puan_ekle(self, puan):
        if not self.oynanabilir_mi():
            raise GecersizDurumHatasi(f"'{self.title}' yayında değil, puanlanamaz")
        self._puanlar.append(self.puani_dogrula(puan))

    # Oyunun bilgilerini sözlük olarak döndürür
    def sozluge_cevir(self):
        return {
            "sinif": type(self).__name__,
            "game_id": self.game_id,
            "title": self.title,
            "genre": self.genre,
            "min_tier": self.min_tier,
            "play_count": self.play_count,
            "status": self.status,
            "puanlar": list(self._puanlar),
        }

    # Sözlükteki bilgilerden ilgili alt sınıfın nesnesini oluşturur
    @classmethod
    def sozlukten_olustur(cls, veri):
        alanlar = {anahtar: deger for anahtar, deger in veri.items() if anahtar not in ("sinif", "play_count", "status", "puanlar")}
        oyun = cls(**alanlar)
        oyun._play_count = cls.negatif_olmayan_tamsayi_dogrula(veri.get("play_count", 0), "Oynanma sayısı")
        status = veri.get("status", "draft")
        if status not in cls.GECERLI_DURUMLAR:
            raise GecersizOyunVerisiHatasi(f"Geçersiz durum: {status}")
        oyun._status = status
        oyun._puanlar = [cls.puani_dogrula(puan) for puan in veri.get("puanlar", [])]
        return oyun

    # Şimdiye kadar oluşturulan oyun nesnesi sayısını döndürür
    @classmethod
    def olusturulan_sayisi(cls):
        return GameBase._olusturulan_sayisi

    # Metnin boş olmadığını kontrol eder ve kırpılmış hâlini döndürür
    @staticmethod
    def metni_temizle(deger, alan_adi):
        if not isinstance(deger, str) or not deger.strip():
            raise GecersizOyunVerisiHatasi(f"{alan_adi} boş olamaz")
        return deger.strip()

    # Değerin pozitif tam sayı olduğunu kontrol eder
    @staticmethod
    def pozitif_tamsayi_dogrula(deger, alan_adi):
        if isinstance(deger, bool) or not isinstance(deger, int) or deger <= 0:
            raise GecersizOyunVerisiHatasi(f"{alan_adi} pozitif tam sayı olmalı")
        return deger

    # Değerin negatif olmayan tam sayı olduğunu kontrol eder
    @staticmethod
    def negatif_olmayan_tamsayi_dogrula(deger, alan_adi):
        if isinstance(deger, bool) or not isinstance(deger, int) or deger < 0:
            raise GecersizOyunVerisiHatasi(f"{alan_adi} negatif olamaz")
        return deger

    # Puanın izin verilen aralıkta bir tam sayı olduğunu kontrol eder
    @staticmethod
    def puani_dogrula(puan):
        if isinstance(puan, bool) or not isinstance(puan, int):
            raise GecersizOyunVerisiHatasi("Puan tam sayı olmalı")
        if not GameBase.EN_DUSUK_PUAN <= puan <= GameBase.EN_YUKSEK_PUAN:
            raise GecersizOyunVerisiHatasi(f"Puan {GameBase.EN_DUSUK_PUAN}-{GameBase.EN_YUKSEK_PUAN} arasında olmalı")
        return puan

    # Oyunun kısa metin gösterimini döndürür
    def __str__(self):
        return f"[{self.game_id}] {self.title} ({self.oyun_turu()}, {self.genre}) - {self.status}"

    # Oyunun geliştirici için gösterimini döndürür
    def __repr__(self):
        return f"{type(self).__name__}(game_id={self.game_id}, title='{self.title}')"

    # İki oyunu kimlik numarasına göre karşılaştırır
    def __eq__(self, diger):
        if not isinstance(diger, GameBase):
            return NotImplemented
        return self.game_id == diger.game_id

    # Oyunun eşitlikle uyumlu özet değerini döndürür
    def __hash__(self):
        return hash(self.game_id)

    # Oyunun tür adını döndürür
    @abstractmethod
    def oyun_turu(self):
        pass

    # Oyunu kendi türüne göre tanıtan metni döndürür
    @abstractmethod
    def tanit(self):
        pass

    # Oyunun akıcı oynanması için gereken internet hızını (Mbps) döndürür
    @abstractmethod
    def gereken_bant_genisligi(self):
        pass

    # Bir oturumda oyunun ortalama kaç dakika oynandığını tahmin eder
    @abstractmethod
    def tahmini_oturum_suresi(self):
        pass

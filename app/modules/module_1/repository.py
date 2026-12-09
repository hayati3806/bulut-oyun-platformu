from .base import GameBase, KatalogHatasi


# Aranan oyun depoda bulunmadığında fırlatılır
class OyunBulunamadiHatasi(KatalogHatasi):
    pass


# Aynı kimlik numarasıyla ikinci oyun eklenmeye çalışıldığında fırlatılır
class TekrarlananOyunHatasi(KatalogHatasi):
    pass


# Oyunları kimlik numarasına göre bellekte saklayan depo
class OyunDeposu:

    # Boş bir oyun deposu oluşturur
    def __init__(self):
        self._oyunlar = {}

    # Depoya yeni bir oyun ekler
    def ekle(self, oyun):
        if not isinstance(oyun, GameBase):
            raise TypeError("Depoya sadece oyun nesneleri eklenebilir")
        if oyun.game_id in self._oyunlar:
            raise TekrarlananOyunHatasi(f"{oyun.game_id} numaralı oyun zaten kayıtlı")
        self._oyunlar[oyun.game_id] = oyun
        return oyun

    # Verilen kimlik numarasındaki oyunu depodan siler ve döndürür
    def sil(self, game_id):
        if game_id not in self._oyunlar:
            raise OyunBulunamadiHatasi(f"{game_id} numaralı oyun bulunamadı")
        return self._oyunlar.pop(game_id)

    # Kimlik numarasına göre oyunu bulur, yoksa hata fırlatır
    def id_ile_bul(self, game_id):
        oyun = self._oyunlar.get(game_id)
        if oyun is None:
            raise OyunBulunamadiHatasi(f"{game_id} numaralı oyun bulunamadı")
        return oyun

    # Verilen kimlik numarasında oyun olup olmadığını döndürür
    def var_mi(self, game_id):
        return game_id in self._oyunlar

    # Depodaki bütün oyunları liste olarak döndürür
    def tumunu_getir(self):
        return list(self._oyunlar.values())

    # Belirtilen türdeki oyunları döndürür
    def ture_gore_filtrele(self, genre):
        genre = GameBase.metni_temizle(genre, "Tür").lower()
        return [oyun for oyun in self._oyunlar.values() if oyun.genre == genre]

    # Belirtilen durumdaki oyunları döndürür
    def duruma_gore_filtrele(self, status):
        if status not in GameBase.GECERLI_DURUMLAR:
            raise ValueError(f"Geçersiz durum: {status}")
        return [oyun for oyun in self._oyunlar.values() if oyun.status == status]

    # Belirtilen paketle oynanabilen en düşük paket seviyesindeki oyunları döndürür
    def pakete_gore_filtrele(self, paket):
        if paket not in GameBase.GECERLI_PAKETLER:
            raise ValueError(f"Geçersiz paket: {paket}")
        return [oyun for oyun in self._oyunlar.values() if oyun.min_tier == paket]

    # Belirtilen sınıftan (ör. MultiplayerGame) olan oyunları döndürür
    def sinifa_gore_filtrele(self, oyun_sinifi):
        return [oyun for oyun in self._oyunlar.values() if isinstance(oyun, oyun_sinifi)]

    # Başlığı verilen metinle tam olarak eşleşen oyunları döndürür
    def basliga_gore_bul(self, title):
        title = GameBase.metni_temizle(title, "Başlık").lower()
        return [oyun for oyun in self._oyunlar.values() if oyun.title.lower() == title]

    # Her durumda kaç oyun olduğunu sözlük olarak döndürür
    def durum_sayilari(self):
        sayilar = {status: 0 for status in GameBase.GECERLI_DURUMLAR}
        for oyun in self._oyunlar.values():
            sayilar[oyun.status] += 1
        return sayilar

    # Oyunları başlığa göre alfabetik sıralı döndürür
    def basliga_gore_sirala(self):
        return sorted(self._oyunlar.values(), key=lambda oyun: oyun.title.lower())

    # Verilen kimlik numaralarındaki oyunları, bulunamayanları atlayarak döndürür
    def idlere_gore_bul(self, oyun_idleri):
        return [self._oyunlar[game_id] for game_id in oyun_idleri if game_id in self._oyunlar]

    # Yeni eklenecek oyun için sıradaki boş kimlik numarasını döndürür
    def siradaki_id(self):
        return max(self._oyunlar, default=0) + 1

    # Depodaki bütün oyunları siler
    def temizle(self):
        self._oyunlar.clear()

    # Depodaki oyun sayısını döndürür
    def __len__(self):
        return len(self._oyunlar)

    # "id in depo" ifadesinin çalışmasını sağlar
    def __contains__(self, game_id):
        return game_id in self._oyunlar

    # Depodaki oyunlar üzerinde döngü kurulmasını sağlar
    def __iter__(self):
        return iter(list(self._oyunlar.values()))

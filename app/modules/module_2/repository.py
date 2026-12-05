from .base import GameSessionBase, OturumHatasi, GecersizOturumVerisiHatasi


# Oturumlari bellekte tutan depo sinifi
class OturumDeposu:
    def __init__(self):
        self._oturumlar = {}
        self._son_id = 0

    # Siradaki bos oturum ID'sini verir
    def yeni_id(self):
        self._son_id += 1
        while self._son_id in self._oturumlar:
            self._son_id += 1
        return self._son_id

    def ekle(self, oturum):
        if not isinstance(oturum, GameSessionBase):
            raise GecersizOturumVerisiHatasi("Depoya sadece oturum nesnesi eklenebilir.")
        if oturum.session_id in self._oturumlar:
            raise OturumHatasi(f"{oturum.session_id} numarali oturum zaten var.")
        self._oturumlar[oturum.session_id] = oturum
        if oturum.session_id > self._son_id:
            self._son_id = oturum.session_id

    def sil(self, session_id):
        if session_id not in self._oturumlar:
            raise OturumHatasi(f"{session_id} numarali oturum bulunamadi.")
        return self._oturumlar.pop(session_id)

    def id_ile_bul(self, session_id):
        return self._oturumlar.get(session_id)

    def var_mi(self, session_id):
        return session_id in self._oturumlar

    def tumu(self):
        return list(self._oturumlar.values())

    def oyuncuya_gore(self, player_id):
        return [o for o in self._oturumlar.values() if o.player_id == player_id]

    def duruma_gore(self, status):
        if not GameSessionBase.durum_gecerli_mi(status):
            raise GecersizOturumVerisiHatasi(f"Gecersiz durum: {status}")
        return [o for o in self._oturumlar.values() if o.status == status]

    def oyuna_gore(self, game_id):
        return [o for o in self._oturumlar.values() if o.game_id == game_id]

    def ture_gore(self, sinif):
        return [o for o in self._oturumlar.values() if isinstance(o, sinif)]

    def sayi(self):
        return len(self._oturumlar)

    def temizle(self):
        self._oturumlar.clear()
        self._son_id = 0

    def __len__(self):
        return len(self._oturumlar)

    def __contains__(self, session_id):
        return session_id in self._oturumlar

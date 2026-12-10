import importlib


MODULLER = {
    "1": ("Katalog Modulu", "app.modules.module_1.demo"),
    "2": ("Oturum Yonetim Modulu", "app.modules.module_2.demo"),
}


def menu_yaz():
    print()
    print("=" * 40)
    print("   BULUT OYUN PLATFORMU")
    print("=" * 40)
    for numara, (ad, _) in MODULLER.items():
        print(f"{numara}) {ad}")
    print("0) Cikis")


# Secilen modulun demo dosyasini calistirir, hazir degilse haber verir
def modul_calistir(numara):
    ad, yol = MODULLER[numara]
    try:
        demo = importlib.import_module(yol)
    except ImportError:
        print(f"{ad} henuz hazir degil.")
        return
    if hasattr(demo, "calistir"):
        demo.calistir()
    else:
        print(f"{ad} icin calistir() fonksiyonu bulunamadi.")


def main():
    while True:
        menu_yaz()
        secim = input("Seciminiz: ").strip()
        if secim == "0":
            print("Gorusmek uzere!")
            break
        if secim in MODULLER:
            modul_calistir(secim)
        else:
            print("Gecersiz secim, tekrar deneyin.")


if __name__ == "__main__":
    main()

# ============================================================
#  ECDSA — P-256 (secp256r1) Sıfırdan İmplementasyon
#
#  ECDSA NEDİR?
#  Bir mesajın gerçekten senden geldiğini kanıtlayan dijital
#  imza sistemidir. Banka havalesi, yazılım güncellemesi,
#  Bitcoin işlemi hepsi buna benzer sistemlerle korunur.
#
#  NASIL ÇALIŞIR? (3 cümle özet)
#  1) Bir özel anahtar (gizli şifren) ve açık anahtar (herkesin
#     görebileceği kilit) üretirsin.
#  2) Mesajını özel anahtarınla imzalarsın → (r, s) çifti çıkar.
#  3) Karşı taraf açık anahtarınla imzayı doğrular. Mesaj
#     tek bir harf bile değişmişse doğrulama başarısız olur.
#
#  Kullanılan kütüphane: sadece hashlib (SHA-256 için)
#  Geri kalan her şey sıfırdan yazıldı.
# ============================================================

import hashlib   # sadece SHA-256 için — başka hiçbir şey için kullanılmıyor
import os        # güvenli rastgele sayı üretimi için


# ============================================================
#  BÖLÜM 1: EĞRİ PARAMETRELERİ
#
#  Eliptik eğri şu denklemi sağlayan noktalar kümesidir:
#      y^2 = x^3 + ax + b  (mod p)
#
#  P-256, NIST tarafından standart olarak belirlenmiş bir eğridir.
#  Aşağıdaki sayılar bu eğrinin "kimliğidir" — herkes tarafından
#  bilinen sabit değerlerdir, gizli değildir.
# ============================================================

# p: Asal sayı. Tüm koordinat hesapları bu sayıya göre yapılır.
#    Yani hiçbir koordinat bu sayıdan büyük olamaz.
P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF

# a ve b: Eğrinin şeklini belirleyen katsayılar.
#    y^2 = x^3 + ax + b formülündeki sabitler.
A = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFC
B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B

# G: Üreteç nokta. Eğri üzerinde özel bir başlangıç noktasıdır.
#    "Herkesle aynı noktadan başlıyoruz" diye düşün.
GX = 0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296
GY = 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5
G  = (GX, GY)

# n: Grup mertebesi. Anahtar değerleri bu sayıdan küçük olmalı.
N  = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551

# INF: Sonsuz nokta. Normal sayılardaki "0" gibi düşün.
#      Herhangi bir noktaya sonsuz eklersen o nokta değişmez.
INF = None


# ============================================================
#  BÖLÜM 2: MODULER TERS (mod_inv)
#
#  Normal matematikte: 5 / 3 = 5 x (1/3)
#  Modüler matematikte bölme yoktur, bunun yerine "ters" kullanırız.
#  mod_inv(3, 7) bize şunu verir: 3 x ? = 1 (mod 7) -> cevap: 5
#  çünkü 3 x 5 = 15 = 2x7 + 1 -> mod 7 = 1
#
#  Bu fonksiyon "Genişletilmiş Öklid Algoritması" kullanır.
# ============================================================

def mod_inv(a, m):
    """
    a sayisinin m modulune gore tersini bulur.
    Yani: a x sonuc = 1 (mod m) denklemini cozer.

    Nerede kullanilir?
    - Nokta toplamada egim hesabinda (bolme yerine)
    - Imzalamada k'nin tersini bulmak icin
    - Dogrulamada s'nin tersini bulmak icin
    """
    if a == 0:
        raise ZeroDivisionError("Sifirin moduler tersi olmaz!")

    old_r, r = a % m, m
    old_s, s = 1, 0

    while r != 0:
        q        = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s

    return old_s % m   # negatif cikabilir, % m ile pozitife cevir


# ============================================================
#  BÖLÜM 3: ELIIPTIK EGRI NOKTA ARITMETIGI
#
#  Eliptik egri uzerinde "toplama" islemi normal toplamadan farklidir:
#
#  Iki farkli noktayi toplamak (P1 + P2):
#    -> P1 ve P2'yi birlestiren dogru cizilir
#    -> Bu doğrunun egriyle 3. kesisim noktasi bulunur
#    -> O nokta x eksenine gore yansitilir = P1 + P2
#
#  Bir noktayi kendisiyle toplamak (2 x P):
#    -> P noktasindan egriye tegent dogru cizilir
#    -> Tegetin egriyle 2. kesisimi bulunur
#    -> X eksenine yansitilir = 2P
#
#  Skaler carpim (k x G):
#    -> G'yi k defa kendisiyle toplamak anlamina gelir
#    -> k buyuk sayı (256 bit) olunca Double-and-Add kullaniriz
# ============================================================

def point_add(P1, P2):
    """
    Iki egri noktasini toplar: sonuc = P1 + P2

    4 ozel durum:
    1) P1 sonsuz ise -> P2 doner    (0 + P2 = P2)
    2) P2 sonsuz ise -> P1 doner    (P1 + 0 = P1)
    3) P1 == P2 ise  -> point_double cagrilir (tegent yontemi)
    4) P1 ve P2 ters ise -> INF doner (P + (-P) = 0)
    """

    if P1 is INF:
        return P2
    if P2 is INF:
        return P1

    x1, y1 = P1
    x2, y2 = P2

    if x1 == x2:
        if y1 == y2:
            return point_double(P1)   # ayni nokta -> tegent yontemi
        else:
            return INF                # ters nokta -> sonsuz

    # Egim:
    #   Normal matematikte: egim = (y2 - y1) / (x2 - x1)
    #   Moduler matematikte: bolme yok! Tersini carpiyoruz.
    #   lam = (y2 - y1) x mod_inv(x2 - x1, p)  mod p
    lam = (y2 - y1) * mod_inv(x2 - x1, P) % P

    # Sonuc noktasinin koordinatlari:
    #   x3 = lam^2 - x1 - x2  (mod p)
    #   y3 = lam x (x1 - x3) - y1  (mod p)
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P

    return (x3, y3)


def point_double(P1):
    """
    Bir noktayi iki katina alir: sonuc = 2 x P1
    (P1 + P1 — ama tegent yontemiyle)

    Tegent egimi (turev formulunden gelir):
      y^2 = x^3 + ax + b
      Her iki tarafi x'e gore turevet alirsak:
      lam = (3 x x1^2 + a) / (2 x y1)   -> moduler tersle
    """
    if P1 is INF:
        return INF

    x1, y1 = P1

    # Tegent egimi:
    # lam = (3 x x1^2 + a) x mod_inv(2 x y1, p)  mod p
    lam = (3 * x1 * x1 + A) * mod_inv(2 * y1, P) % P

    x3 = (lam * lam - 2 * x1) % P
    y3 = (lam * (x1 - x3) - y1) % P

    return (x3, y3)


def scalar_mult(k, nokta):
    """
    Skaler carpim: k x nokta
    Yani noktayi k kez kendisiyle topla.

    Neden k defa dongu yapmiyoruz?
    Cunku k 256 bit — yani 2^256'ya kadar cikabilir.
    Bu kadar dongu milyarlarca yil surer!

    Bunun yerine "Double-and-Add" (Ikile ve Ekle) kullaniriz:
    k sayisini ikili (binary) sistemde dusun.
    Ornek: k = 13 = 1101 (binary)
      -> Bit 1 (en sag): 1 -> ekle
      -> Bit 2:          0 -> ekleme
      -> Bit 3:          1 -> ekle
      -> Bit 4:          1 -> ekle
      Her adimda noktayi ikiye katla, bit 1 ise ekle.

    Bu sayede ~256 adimda islem tamamlanir.
    """
    sonuc    = INF      # baslangic: sonsuz (kimlik elemani)
    toplanan = nokta    # her adimda iki katina alacagimiz deger

    while k:
        if k & 1:                               # k'nin en sag biti 1 mi?
            sonuc = point_add(sonuc, toplanan)  # evet -> ekle
        toplanan = point_double(toplanan)       # her adimda iki katina al
        k >>= 1                                 # bir sonraki bite gec

    return sonuc


# ============================================================
#  BÖLÜM 4: YARDIMCI FONKSIYONLAR
# ============================================================

def sha256_int(veri: bytes) -> int:
    """
    SHA-256 ozeti alir ve tamsayiya cevirir.

    SHA-256 nedir?
    Herhangi uzunluktaki veriyi 256 bitlik sabit bir ozete donusturur.
    Tek harfini degistir -> tamamen farkli ozet cikar.
    Ama ayni veriden hep ayni ozet cikar.
    """
    ozet = hashlib.sha256(veri).digest()      # 32 baylik ozet
    return int.from_bytes(ozet, "big")         # tamsayiya cevir


def guvenli_rastgele() -> int:
    """
    [1, n-1] araliginda kriptografik olarak guvenli rastgele sayi uretiyor.

    Neden os.urandom?
    Python'un random modulu kriptografi icin yeterince guvenli degil.
    os.urandom isletim sisteminin donanim rastgele sayi ureticisini kullanir.
    """
    while True:
        k = int.from_bytes(os.urandom(32), "big")
        if 1 <= k <= N - 1:
            return k


def cizgi(baslik=""):
    if baslik:
        print(f"\n  --- {baslik} ---")
    else:
        print(f"  " + "-" * 56)


# ============================================================
#  BÖLÜM 5: ANAHTAR URETIMI
#
#  Ozel anahtar (d):
#    -> Sadece sen bilirsin.
#    -> [1, n-1] araliginda rastgele bir sayi.
#    -> Bu sayiyla mesajlarini imzalarsin.
#
#  Acik anahtar (Q):
#    -> Herkese verebilirsin.
#    -> Q = d x G  (ozel anahtarin G ile skaler carpimi)
#    -> Biri Q'yu bilse bile d'yi bulamaz!
#      (Tersini hesaplamak matematiksel olarak imkansizdir
#       — buna "ayrik logaritma problemi" denir)
# ============================================================

def anahtar_uret():
    """Bir cift anahtar uretir: (ozel_anahtar, acik_anahtar)"""

    print("\n" + "=" * 60)
    print("  ADIM 1: ANAHTAR URETIMI")
    print("=" * 60)

    print("""
  Ne yapiyoruz?
  Eliptik egri uzerinde iki anahtar uretiyoruz:

  [*] Ozel anahtar (d): Rastgele buyuk bir sayi. GIZLI kalir.
  [*] Acik anahtar (Q): d x G isleminin sonucu. Herkese verilebilir.

  Guvenlik neden saglanıyor?
  Q = d x G biliniyor ama buradan d bulunamiyor.
  256-bit egride tersini hesaplamak evrenin omrundan uzun surer.
    """)

    # Adim 1: ozel anahtar
    d = guvenli_rastgele()

    print(f"  [1] Rastgele ozel anahtar (d) uretildi:")
    print(f"      d = {d:064x}")
    print(f"      Bu sayi {d.bit_length()} bit uzunlugunda.")
    print(f"      Insan omrunde tahmin edilemez.")

    # Adim 2: acik anahtar
    print(f"\n  [2] Acik anahtar hesaplaniyor: Q = d x G")
    print(f"      (Uretec nokta G, {d.bit_length()} kez skaler carpimla isleniyor...)")

    Q = scalar_mult(d, G)

    print(f"\n      Q hesaplandi:")
    print(f"      Q.x = {Q[0]:064x}")
    print(f"      Q.y = {Q[1]:064x}")
    print("""
  +----------------------------------------------------------+
  |  Ozel anahtar (d) -> GIZLI TUT, kimseyle paylasmma      |
  |  Acik anahtar  (Q) -> Herkese verebilirsin              |
  +----------------------------------------------------------+
    """)

    return d, Q


# ============================================================
#  BÖLÜM 6: IMZALAMA
#
#  Adimlar:
#  1) Mesajin SHA-256 ozetini al -> e
#     (Buyuk mesaji kucuk bir sayiya indirgeriz)
#
#  2) Rastgele k sec (tek kullanimlik gizli sayi)
#     DIKKAT: k her imzada farkli olmali! Ayni k iki kez
#     kullanilirsa ozel anahtar ele gecirilabilir!
#
#  3) R = k x G hesapla, r = R'nin x koordinati mod n
#
#  4) s = k^(-1) x (e + r x d)  mod n
#     Bu formul hem mesaji (e) hem ozel anahtari (d)
#     hem de rastgele k'yi birlestirir.
#
#  5) Imza = (r, s) cifti
# ============================================================

def imzala(mesaj: bytes, ozel_anahtar: int):
    """Mesaji ozel anahtarla imzalar. Sonuc: (r, s) cifti"""

    print("\n" + "=" * 60)
    print("  ADIM 2: IMZALAMA")
    print("=" * 60)

    print(f"""
  Ne yapiyoruz?
  Mesaji ozel anahtarimizla imzaliyoruz.
  Cikti: (r, s) cifti. Bu iki sayi bizim "imzamiz"dir.

  Mesaj: "{mesaj.decode(errors='replace')}"
    """)

    # -- Adim 1: Mesaj ozeti --
    cizgi("Adim 1: Mesaj ozetini al (SHA-256)")
    e = sha256_int(mesaj)
    print(f"""
  Mesaj direk kullanilmaz — once SHA-256 ile ozetlenir.
  Bu sayede kisa bir sayi elde edilir ve imzalamak kolaylasir.
  Mesajin tek harfi degisse SHA-256 ciktisi tamamen degisir.

  e = SHA-256("{mesaj.decode(errors='replace')}")
  e = {e:064x}
    """)

    while True:

        # -- Adim 2: Rastgele k --
        cizgi("Adim 2: Rastgele k sec (tek kullanimlik)")
        k = guvenli_rastgele()

        print(f"""
  k = rastgele sayi (her imzada FARKLI olmali!)
  k = {k:064x}

  UYARI: Ayni k iki kez kullanilirsa
  saldirgan ozel anahtari hesaplayabilir!
  Gercek sistemlerde k deterministik secilir (RFC 6979)
        """)

        # -- Adim 3: R = k x G --
        cizgi("Adim 3: R = k x G hesapla, r = R.x mod n")
        R = scalar_mult(k, G)
        r = R[0] % N

        print(f"""
  k tane G noktasini toplayarak R noktasini buluruz.
  (Double-and-Add ile ~256 adimda hesaplanir)

  R = k x G
  R.x = {R[0]:064x}
  R.y = {R[1]:064x}

  r = R.x mod n
  r = {r:064x}
        """)

        if r == 0:
            print("  r = 0 cikti! Cok nadir ama gecersiz. Yeni k deneniyor...")
            continue

        # -- Adim 4: s hesapla --
        cizgi("Adim 4: s = k^(-1) x (e + r x d)  mod n")
        k_inv = mod_inv(k, N)
        s     = k_inv * (e + r * ozel_anahtar) % N

        print(f"""
  Bu formul mesaji (e), ozel anahtari (d) ve k'yi birlestirir.

  k^(-1) = moduler ters(k, n)
  k^(-1) = {k_inv:064x}

  s = k^(-1) x (e + r x d)  mod n
  s = {s:064x}

  (e + r x d) icinde hem mesaj ozeti hem ozel anahtar var.
  k^(-1) ile carpmak bunu "sifreler" — sadece dogru anahtar cozer.
        """)

        if s == 0:
            print("  s = 0 cikti! Cok nadir ama gecersiz. Yeni k deneniyor...")
            continue

        break

    print(f"""
  +----------------------------------------------------------+
  |  IMZA (r, s) cifti:                                     |
  |                                                          |
  |  r = {r:064x}  |
  |  s = {s:064x}  |
  |                                                          |
  |  Bu iki sayi = dijital imzan.                           |
  |  Mesajla birlikte karsı tarafa gonderilir.              |
  +----------------------------------------------------------+
    """)

    return (r, s)


# ============================================================
#  BÖLÜM 7: DOGRULAMA
#
#  Dogrulayan kiside ne var?
#  -> Mesaj, Imza (r, s), Acik anahtar Q
#  -> Ozel anahtar YOK (gerekmiyor!)
#
#  Adimlar:
#  1) r ve s gecerli aralikta mi?
#  2) e = SHA-256(mesaj)
#  3) w = s^(-1) mod n
#  4) u1 = e x w mod n
#     u2 = r x w mod n
#  5) X = u1 x G + u2 x Q
#  6) X.x mod n == r  ise  GECERLI,  degilse  GECERSIZ
#
#  Neden isliyor? (matematik)
#  s = k^(-1)(e + rd) -> k = s^(-1)(e + rd) = u1 + u2*d
#  k*G = u1*G + u2*d*G = u1*G + u2*Q = X
#  Dolayisiyla X.x = R.x = r olmali.
# ============================================================

def dogrula(mesaj: bytes, imza: tuple, acik_anahtar):
    """
    Imzayi acik anahtarla dogrular.
    Ozel anahtara gerek yoktur!
    Sonuc: True (gecerli) veya False (gecersiz)
    """

    r, s = imza

    print("\n" + "=" * 60)
    print("  ADIM 3: DOGRULAMA")
    print("=" * 60)

    print(f"""
  Ne yapiyoruz?
  Imzayi acik anahtarla kontrol ediyoruz.
  Ozel anahtara ihtiyac yok — bu ECDSA'nin gucudur.

  Elimizde olanlar:
  * Mesaj        : "{mesaj.decode(errors='replace')}"
  * Imza r       : {r:064x}
  * Imza s       : {s:064x}
  * Acik anahtar : (Q.x, Q.y)
    """)

    # -- Adim 1: Aralik kontrolu --
    cizgi("Adim 1: r ve s gecerli aralikta mi?")
    if not (1 <= r <= N - 1) or not (1 <= s <= N - 1):
        print("""
  r veya s, [1, n-1] araligi disinda!
  Bu imza zaten gecersiz sayilir.
  Sonuc: GECERSIZ
        """)
        return False

    print("""
  r icinde [1, n-1] -> OK
  s icinde [1, n-1] -> OK
  Aralik kontrolu gecti.
    """)

    # -- Adim 2: Mesaj ozeti --
    cizgi("Adim 2: Mesajin SHA-256 ozetini hesapla")
    e = sha256_int(mesaj)
    print(f"""
  Imzalayan tarafta da ayni SHA-256 uygulandi.
  Eger mesaj degistiyse e farkli cikar -> dogrulama basarisiz olur.

  e = SHA-256(mesaj)
  e = {e:064x}
    """)

    # -- Adim 3: w = s^(-1) --
    cizgi("Adim 3: w = s^(-1) mod n")
    w = mod_inv(s, N)
    print(f"""
  s'nin moduler tersini aliyoruz.
  Imzalamada kullanilan k'ya erisemeyiz ama s uzerinden
  dolayli olarak k'ya ulasabiliriz.

  w = s^(-1) mod n
  w = {w:064x}
    """)

    # -- Adim 4: u1 ve u2 --
    cizgi("Adim 4: u1 ve u2 hesapla")
    u1 = e * w % N
    u2 = r * w % N
    print(f"""
  Bu iki sayiyi kullanarak imzalamadaki R noktasini yeniden
  uretmeye calisiyoruz — k'yi bilmeden!

  u1 = e x w  mod n = {u1:064x}
  u2 = r x w  mod n = {u2:064x}
    """)

    # -- Adim 5: X = u1*G + u2*Q --
    cizgi("Adim 5: X = u1 x G + u2 x Q hesapla")
    print(f"""
  Imzalamada R = k x G idi.
  Burada u1 x G + u2 x Q hesapliyoruz.
  Matematik dogruysa bu nokta R ile ayni cikacak.
    """)
    X1 = scalar_mult(u1, G)
    X2 = scalar_mult(u2, acik_anahtar)
    X  = point_add(X1, X2)

    if X is INF:
        print("  X = Sonsuz nokta cikti -> imza gecersiz!")
        return False

    print(f"""
  u1 x G = ({X1[0]:064x} ...)
  u2 x Q = ({X2[0]:064x} ...)

  X = u1 x G + u2 x Q
  X.x = {X[0]:064x}
  X.y = {X[1]:064x}
    """)

    # -- Adim 6: Karsilastir --
    cizgi("Adim 6: X.x mod n == r ?")
    x_mod_n = X[0] % N
    gecerli = (x_mod_n == r)

    print(f"""
  X.x mod n = {x_mod_n:064x}
  r         = {r:064x}

  Bunlar esit mi? -> {"EVET" if gecerli else "HAYIR"}
    """)

    if gecerli:
        print("""
  +----------------------------------------------------------+
  |  DOGRULAMA SONUCU: IMZA GECERLI                         |
  |  Mesaj degismemis. Imza gercekten bu kisiden.           |
  +----------------------------------------------------------+
        """)
    else:
        print("""
  +----------------------------------------------------------+
  |  DOGRULAMA SONUCU: IMZA GECERSIZ                        |
  |  Mesaj degismis ya da imza sahte!                       |
  +----------------------------------------------------------+
        """)

    return gecerli


# ============================================================
#  BÖLÜM 8: TAHRIF TESTI
#
#  ECDSA'nin en guclu ozelligi: mesaj tek bir bit degisse
#  imza aninda gecersiz olur. Bu test bunu kanitlar.
# ============================================================

def tahrif_testi(mesaj, imza, acik_anahtar):
    """Mesaj degistirilirse imzanin gecersiz oldugunu gosterir."""

    print("\n" + "=" * 60)
    print("  ADIM 4: TAHRIF TESTI")
    print("=" * 60)

    print(f"""
  Ne yapiyoruz?
  Mesaji biraz degistirip ayni imzayla dogrulamaya calisiyoruz.
  Beklenen sonuc: dogrulama BASARISIZ olmali.

  Orijinal mesaj  : "{mesaj.decode()}"
    """)

    sahte = mesaj + b" [MESAJ TAHRIP EDILDI]"
    print(f"  Tahrip edilmis : \"{sahte.decode()}\"")
    print(f"\n  Ayni (r,s) imzasiyla dogrulama yapiliyor...\n")

    sonuc = dogrula(sahte, imza, acik_anahtar)

    print(f"""
  Tahrip edilmis mesajla sonuc: {"GECERLI (beklenmedik!)" if sonuc else "GECERSIZ (beklenen sonuc)"}

  Neden gecersiz?
  Mesaj degisince SHA-256 ozeti (e) tamamen farkli cikti.
  Bu, u1 ve u2'yi degistirdi.
  Bu da X noktasini degistirdi.
  X.x artik r'ye esit degil -> imza gecersiz!

  Sonuc: Mesaj 1 karakter bile degisse imza patlar.
    """)


# ============================================================
#  ANA PROGRAM
# ============================================================

if __name__ == "__main__":

    MESAJ = b"Merhaba, bu mesaj ECDSA ile imzalanacak!"

    print("\n" + "*" * 60)
    print("  ECDSA P-256 — ADIM ADIM ACIKLAMALI DEMO")
    print("*" * 60)
    print(f"""
  Bu program ECDSA'nin 4 temel adimini gosterir:
    1) Anahtar uretimi  (ozel + acik anahtar)
    2) Imzalama         (mesaj -> imza (r,s))
    3) Dogrulama        (imza gercek mi?)
    4) Tahrif testi     (mesaj degisirse imza patlar mi?)

  Imzalanacak mesaj: "{MESAJ.decode()}"
    """)

    # 1) Anahtar uretimi
    ozel_anahtar, acik_anahtar = anahtar_uret()

    # 2) Imzalama
    imza = imzala(MESAJ, ozel_anahtar)

    # 3) Dogrulama
    sonuc = dogrula(MESAJ, imza, acik_anahtar)

    # 4) Tahrif testi
    tahrif_testi(MESAJ, imza, acik_anahtar)

    # Genel ozet
    print("\n" + "=" * 60)
    print("  GENEL OZET")
    print("=" * 60)
    print(f"""
  Mesaj        : {MESAJ.decode()}

  Ozel anahtar : {ozel_anahtar:064x}

  Acik anahtar :
    Q.x = {acik_anahtar[0]:064x}
    Q.y = {acik_anahtar[1]:064x}

  Imza r       : {imza[0]:064x}
  Imza s       : {imza[1]:064x}

  Dogrulama    : {"BASARILI" if sonuc else "HATA"}
    """)
    print("=" * 60)
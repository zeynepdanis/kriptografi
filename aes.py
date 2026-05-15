# ============================================================
#  AES-128 — Sıfırdan İmplementasyon (Kütüphane Kullanılmadı)
#  Adım adım şifreleme & şifre çözme görselleştirmesi
# ============================================================

# ---------- S-Box ve Ters S-Box ----------
SBOX = [
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
]

INV_SBOX = [0] * 256
for i, v in enumerate(SBOX):
    INV_SBOX[v] = i

# Round constant (anahtar genişletme için)
RCON = [0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1b,0x36]


# ============================================================
#  Yardımcı Fonksiyonlar
# ============================================================

def xtime(b):
    """GF(2^8) alanında 2 ile çarpma."""
    return ((b << 1) ^ 0x1b) & 0xff if b & 0x80 else (b << 1) & 0xff

def gmul(a, b):
    """GF(2^8) alanında genel çarpma."""
    result = 0
    for _ in range(8):
        if b & 1:
            result ^= a
        a = xtime(a)
        b >>= 1
    return result

def matrix_to_hex(state):
    """4x4 durum matrisini hex string'e çevirir."""
    result = ""
    for row in range(4):
        for col in range(4):
            result += f"{state[row][col]:02X} "
        result += "\n"
    return result.strip()

def bytes_to_state(data: bytes) -> list:
    """16 baytlık veriyi 4x4 matrise dönüştürür (sütun bazlı)."""
    state = [[0]*4 for _ in range(4)]
    for i in range(16):
        state[i % 4][i // 4] = data[i]
    return state

def state_to_bytes(state: list) -> bytes:
    """4x4 matrisi tekrar 16 bayta dönüştürür."""
    result = []
    for col in range(4):
        for row in range(4):
            result.append(state[row][col])
    return bytes(result)

def print_step(baslik, state, aciklama=""):
    """Adım adım görselleştirme için matris yazdırır."""
    print(f"\n  ┌─ {baslik} {'─'*(40-len(baslik))}")
    if aciklama:
        print(f"  │  {aciklama}")
        print(f"  │")
    for row in range(4):
        satir = "  │   "
        for col in range(4):
            satir += f"{state[row][col]:02X}  "
        print(satir)
    print(f"  └{'─'*45}")


# ============================================================
#  Anahtar Genişletme (Key Expansion)
# ============================================================

def key_expansion(key: bytes) -> list:
    """
    128-bit anahtardan 11 tur anahtarı üretir.
    Toplam 44 kelime (her kelime 4 bayt) döner.
    """
    w = []
    # İlk 4 kelime doğrudan anahtardan
    for i in range(4):
        w.append(list(key[i*4 : i*4+4]))

    for i in range(4, 44):
        temp = w[i-1][:]
        if i % 4 == 0:
            # RotWord: sola döndür
            temp = temp[1:] + temp[:1]
            # SubWord: S-Box uygula
            temp = [SBOX[b] for b in temp]
            # Rcon XOR
            temp[0] ^= RCON[i // 4 - 1]
        w.append([w[i-4][j] ^ temp[j] for j in range(4)])

    return w

def get_round_key(w, round_num) -> list:
    """Verilen tur için 4x4 tur anahtarı matrisini döner."""
    rk = [[0]*4 for _ in range(4)]
    for col in range(4):
        word = w[round_num * 4 + col]
        for row in range(4):
            rk[row][col] = word[row]
    return rk


# ============================================================
#  AES Temel Dönüşümleri — Şifreleme
# ============================================================

def add_round_key(state, round_key):
    """Her hücreyi tur anahtarıyla XOR'lar."""
    return [[state[r][c] ^ round_key[r][c] for c in range(4)] for r in range(4)]

def sub_bytes(state):
    """Her baytı S-Box tablosuna göre değiştirir (non-lineer karışıklık)."""
    return [[SBOX[state[r][c]] for c in range(4)] for r in range(4)]

def shift_rows(state):
    """
    Satırları sola döndürür:
      Satır 0: değişmez
      Satır 1: 1 bayt sola
      Satır 2: 2 bayt sola
      Satır 3: 3 bayt sola
    """
    new_state = [row[:] for row in state]
    for r in range(1, 4):
        new_state[r] = state[r][r:] + state[r][:r]
    return new_state

def mix_columns(state):
    """
    Her sütunu GF(2^8) üzerinde sabit matrisle çarpar.
    Güçlü difüzyon sağlar.
    """
    new_state = [[0]*4 for _ in range(4)]
    for c in range(4):
        s = [state[r][c] for r in range(4)]
        new_state[0][c] = gmul(s[0],2) ^ gmul(s[1],3) ^ s[2]          ^ s[3]
        new_state[1][c] = s[0]          ^ gmul(s[1],2) ^ gmul(s[2],3) ^ s[3]
        new_state[2][c] = s[0]          ^ s[1]          ^ gmul(s[2],2) ^ gmul(s[3],3)
        new_state[3][c] = gmul(s[0],3) ^ s[1]          ^ s[2]          ^ gmul(s[3],2)
    return new_state


# ============================================================
#  AES Temel Dönüşümleri — Şifre Çözme
# ============================================================

def inv_sub_bytes(state):
    """Ters S-Box uygular."""
    return [[INV_SBOX[state[r][c]] for c in range(4)] for r in range(4)]

def inv_shift_rows(state):
    """Satırları sağa döndürür (ShiftRows'un tersi)."""
    new_state = [row[:] for row in state]
    for r in range(1, 4):
        new_state[r] = state[r][4-r:] + state[r][:4-r]
    return new_state

def inv_mix_columns(state):
    """Ters MixColumns — ters sabit matris kullanır."""
    new_state = [[0]*4 for _ in range(4)]
    for c in range(4):
        s = [state[r][c] for r in range(4)]
        new_state[0][c] = gmul(s[0],14) ^ gmul(s[1],11) ^ gmul(s[2],13) ^ gmul(s[3],9)
        new_state[1][c] = gmul(s[0],9)  ^ gmul(s[1],14) ^ gmul(s[2],11) ^ gmul(s[3],13)
        new_state[2][c] = gmul(s[0],13) ^ gmul(s[1],9)  ^ gmul(s[2],14) ^ gmul(s[3],11)
        new_state[3][c] = gmul(s[0],11) ^ gmul(s[1],13) ^ gmul(s[2],9)  ^ gmul(s[3],14)
    return new_state


# ============================================================
#  AES Şifreleme (Adım Adım Görselleştirmeli)
# ============================================================

def aes_encrypt(plaintext: bytes, key: bytes, verbose=True) -> bytes:
    """
    AES-128 şifreleme.
    verbose=True → her adımı ekrana yazdırır.
    """
    assert len(plaintext) == 16, "Düz metin 16 bayt olmalı!"
    assert len(key) == 16,       "Anahtar 16 bayt (128-bit) olmalı!"

    w = key_expansion(key)
    state = bytes_to_state(plaintext)

    if verbose:
        print("\n" + "="*50)
        print("  AES-128 ŞİFRELEME — ADIM ADIM")
        print("="*50)
        print(f"\n  Düz Metin : {plaintext.decode(errors='replace')}")
        print(f"  Anahtar   : {key.decode(errors='replace')}")
        print_step("Başlangıç Durumu", state, "Metin 4x4 matrise yerleştirildi")

    # ── Ön Tur: AddRoundKey ──
    rk = get_round_key(w, 0)
    state = add_round_key(state, rk)
    if verbose:
        print_step("Tur 0 → AddRoundKey", state, "İlk tur anahtarıyla XOR")

    # ── Ana Turlar 1-9 ──
    for round_num in range(1, 10):
        if verbose:
            print(f"\n  {'─'*48}")
            print(f"  TUR {round_num}")
            print(f"  {'─'*48}")

        state = sub_bytes(state)
        if verbose:
            print_step(f"Tur {round_num} → SubBytes", state, "Her bayt S-Box'tan geçirildi")

        state = shift_rows(state)
        if verbose:
            print_step(f"Tur {round_num} → ShiftRows", state, "Satırlar sola kaydırıldı")

        state = mix_columns(state)
        if verbose:
            print_step(f"Tur {round_num} → MixColumns", state, "Sütunlar GF(2^8)'de karıştırıldı")

        rk = get_round_key(w, round_num)
        state = add_round_key(state, rk)
        if verbose:
            print_step(f"Tur {round_num} → AddRoundKey", state, f"{round_num}. tur anahtarıyla XOR")

    # ── Son Tur 10: MixColumns YOK ──
    if verbose:
        print(f"\n  {'─'*48}")
        print(f"  TUR 10 (Son Tur — MixColumns yok)")
        print(f"  {'─'*48}")

    state = sub_bytes(state)
    if verbose:
        print_step("Tur 10 → SubBytes", state)

    state = shift_rows(state)
    if verbose:
        print_step("Tur 10 → ShiftRows", state)

    rk = get_round_key(w, 10)
    state = add_round_key(state, rk)
    if verbose:
        print_step("Tur 10 → AddRoundKey", state, "Son tur anahtarıyla XOR")

    ciphertext = state_to_bytes(state)

    if verbose:
        print(f"\n  {'='*50}")
        print(f"  ŞİFRELİ METİN (hex): {ciphertext.hex().upper()}")
        print(f"  {'='*50}\n")

    return ciphertext


# ============================================================
#  AES Şifre Çözme (Adım Adım Görselleştirmeli)
# ============================================================

def aes_decrypt(ciphertext: bytes, key: bytes, verbose=True) -> bytes:
    """
    AES-128 şifre çözme.
    verbose=True → her adımı ekrana yazdırır.
    """
    assert len(ciphertext) == 16, "Şifreli metin 16 bayt olmalı!"
    assert len(key) == 16,        "Anahtar 16 bayt (128-bit) olmalı!"

    w = key_expansion(key)
    state = bytes_to_state(ciphertext)

    if verbose:
        print("\n" + "="*50)
        print("  AES-128 ŞİFRE ÇÖZME — ADIM ADIM")
        print("="*50)
        print(f"\n  Şifreli Metin : {ciphertext.hex().upper()}")
        print_step("Başlangıç Durumu", state, "Şifreli metin 4x4 matrise yerleştirildi")

    # ── İlk Adım: Son tur anahtarını uygula ──
    rk = get_round_key(w, 10)
    state = add_round_key(state, rk)
    if verbose:
        print_step("Tur 10 → AddRoundKey", state, "10. tur anahtarıyla XOR")

    # ── Ters Turlar 9-1 ──
    for round_num in range(9, 0, -1):
        if verbose:
            print(f"\n  {'─'*48}")
            print(f"  TERS TUR {round_num}")
            print(f"  {'─'*48}")

        state = inv_shift_rows(state)
        if verbose:
            print_step(f"Tur {round_num} → InvShiftRows", state, "Satırlar sağa kaydırıldı")

        state = inv_sub_bytes(state)
        if verbose:
            print_step(f"Tur {round_num} → InvSubBytes", state, "Her bayt ters S-Box'tan geçirildi")

        rk = get_round_key(w, round_num)
        state = add_round_key(state, rk)
        if verbose:
            print_step(f"Tur {round_num} → AddRoundKey", state, f"{round_num}. tur anahtarıyla XOR")

        state = inv_mix_columns(state)
        if verbose:
            print_step(f"Tur {round_num} → InvMixColumns", state, "Ters sütun karıştırma")

    # ── Son Adım: Tur 0 ──
    if verbose:
        print(f"\n  {'─'*48}")
        print(f"  SON ADIM")
        print(f"  {'─'*48}")

    state = inv_shift_rows(state)
    if verbose:
        print_step("InvShiftRows", state)

    state = inv_sub_bytes(state)
    if verbose:
        print_step("InvSubBytes", state)

    rk = get_round_key(w, 0)
    state = add_round_key(state, rk)
    if verbose:
        print_step("AddRoundKey (Tur 0)", state, "İlk tur anahtarıyla XOR")

    plaintext = state_to_bytes(state)

    if verbose:
        print(f"\n  {'='*50}")
        print(f"  ÇÖZÜLEN METİN: {plaintext.decode(errors='replace')}")
        print(f"  {'='*50}\n")

    return plaintext


# ============================================================
#  PKCS#7 Padding (16 baytın katı olmayan metinler için)
# ============================================================

def pkcs7_pad(data: bytes) -> bytes:
    """Veriyi 16 baytın katına tamamlar."""
    pad_len = 16 - (len(data) % 16)
    return data + bytes([pad_len] * pad_len)

def pkcs7_unpad(data: bytes) -> bytes:
    """Padding'i kaldırır."""
    pad_len = data[-1]
    return data[:-pad_len]


# ============================================================
#  Kullanıcı Arayüzü (Terminal)
# ============================================================

def menu():
    print("\n" + "="*50)
    print("  AES-128 ŞİFRELEME ARACI")
    print("="*50)
    print("  1) Şifrele")
    print("  2) Şifre Çöz")
    print("  3) Çıkış")
    print("="*50)
    return input("  Seçim: ").strip()

def get_key(prompt) -> bytes:
    """Anahtarı alır; 16 bayta tamamlar veya kırpar."""
    val = input(prompt).encode()
    if len(val) < 16:
        val = val.ljust(16)
    return val[:16]

def main():
    while True:
        secim = menu()

        if secim == "1":
            print("\n  [Metin herhangi bir uzunlukta olabilir; otomatik padding uygulanır]\n")
            metin_str = input("  Düz metin girin  : ").encode()
            anahtar   = get_key("  Anahtar girin (16 karakter): ")
            verbose   = input("  Adım adım göster? (e/h): ").strip().lower() == "e"

            padded  = pkcs7_pad(metin_str)          # 16'nın katına tamamla
            bloklar = [padded[i:i+16] for i in range(0, len(padded), 16)]

            print(f"\n  Toplam {len(bloklar)} blok şifrelenecek.\n")
            tum_sifreli = b""
            for idx, blok in enumerate(bloklar):
                print(f"  ── Blok {idx+1} ──")
                tum_sifreli += aes_encrypt(blok, anahtar, verbose=verbose)

            print(f"\n  Tüm şifreli metin (hex): {tum_sifreli.hex().upper()}")

        elif secim == "2":
            print("\n  [Şifreli metin hex olarak girilmeli, örnek: 3AD77BB40D7A3660A89ECAF32466EF97]\n")
            hex_metin = input("  Şifreli metin (hex): ").strip().replace(" ", "")
            try:
                sifreli = bytes.fromhex(hex_metin)
            except ValueError:
                print("  Hata: Geçersiz hex değeri!")
                continue
            if len(sifreli) % 16 != 0:
                print("  Hata: Şifreli metin 16 baytın katı olmalı!")
                continue
            anahtar = get_key("  Anahtar girin (16 karakter): ")
            verbose = input("  Adım adım göster? (e/h): ").strip().lower() == "e"

            bloklar = [sifreli[i:i+16] for i in range(0, len(sifreli), 16)]
            tum_cozulmus = b""
            for idx, blok in enumerate(bloklar):
                print(f"\n  ── Blok {idx+1} ──")
                tum_cozulmus += aes_decrypt(blok, anahtar, verbose=verbose)

            tum_cozulmus = pkcs7_unpad(tum_cozulmus)
            print(f"\n  Çözülen metin: {tum_cozulmus.decode(errors='replace')}")

        elif secim == "3":
            print("\n  Çıkılıyor...\n")
            break
        else:
            print("  Geçersiz seçim!")


# ============================================================
#  Giriş Noktası — Sabit metin ve anahtar ile demo
# ============================================================

if __name__ == "__main__":

    # ── Buraya istediğin metni ve anahtarı yaz (tam 16 karakter) ──
    METIN   = b"Merhaba Berker!!"
    ANAHTAR = b"SuperGizliAnahtr"

    # ── ŞİFRELEME (adım adım) ──
    sifreli = aes_encrypt(METIN, ANAHTAR, verbose=True)

    # ── ŞİFRE ÇÖZME (adım adım) ──
    cozulmus = aes_decrypt(sifreli, ANAHTAR, verbose=True)

    # ── ÖZET ──
    print("\n" + "="*50)
    print("  ÖZET")
    print("="*50)
    print(f"  Orijinal   : {METIN.decode()}")
    print(f"  Şifreli    : {sifreli.hex().upper()}")
    print(f"  Çözülmüş   : {cozulmus.decode()}")
    print(f"  Doğrulama  : {'✓ BAŞARILI' if cozulmus == METIN else '✗ HATA'}")
    print("="*50)
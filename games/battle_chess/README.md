# Battle Chess 1551 · TCBM2SD

[Battle Chess na jednym D80](../battle_chess.d80?raw=true) zawiera obie strony wersji 1551 Ceekaya. Zamontuj obraz na urządzeniu 8 i uruchom:

```basic
LOAD"BATTLE CHESS",8
RUN
```

Spacja przewija dwa ekrany wprowadzenia. Gra automatycznie wybiera strony A i B i zapisuje partie w tym samym D80. Kopiarka dyskietek została pominięta przy starcie, ponieważ obie strony są już w obrazie.

## Źródło i autorstwo

Wersja 1551 Ceekaya: [Battle Chess 1551](https://plus4world.powweb.com/software/Battle_Chess_1551).

Patch TCBM2SD: Maciej „YTM/Elysium” Witkowiak.

## Budowanie

Wymaga Pythona 3, ACME i `c1541` z VICE. Użyj obu obrazów 1551 z wersji Ceekaya. Skrypt sprawdza ich sumy SHA-256 i zachowuje wejściowe D64.

```sh
python3 build.py /ścieżka/battle_chess_1551_a.d64 /ścieżka/battle_chess_1551_b.d64 ../battle_chess.d80
```

## Dostęp do dysku

Strona A zajmuje ścieżki 1–35, a B ścieżki 40–74. Numery sektorów pozostają takie jak w D64. Sektory obu stron są zarezerwowane w BAM. KERNAL ładuje publiczny PRG, a gra używa poleceń U0 TCBM2SD do szybkich odczytów i zapisów sektorowych. Wejście `$23c9` zachowuje konwencję wskaźnika i pomijania początku sektora, której używa oryginalny kod. Przerwanie rastrowe nadal przełącza zegar TED, a dwa zapisy do pamięci poprzedniego loadera zostały usunięte.

## Test w VICE

```sh
python3 -B tests/test_vice.py /ścieżka/do/xplus4-z-backendem-tcbm2sd
```

Test oczekuje wersji VICE z backendem Pi1551 TCBM2SD używanym przez testy Dragon Wars D82. Montuje kopię D80, ładuje grę przez KERNAL, przechodzi przez intro do planszy i sprawdza zapis oraz odczyt pierwszego slotu. Obraz wydania pozostaje gotowy do nowej gry.

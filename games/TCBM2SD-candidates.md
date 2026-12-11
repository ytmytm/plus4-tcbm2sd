# Kandydaci z TODO.txt

| Gra | Co wiadomo i od czego zacząć |
| --- | --- |
| Battle Chess 1551 | Dwie lokalne strony z odczytem i zapisem sektorowym. [Patch TCBM2SD na jednym D80](battle_chess/README.md). |
| Spy Collection | Wszystkie wpisy katalogu lokalnego D64 prowadzą do tego samego bloku startowego `2/2`. Zawiera polecenie `B-E 2 0 18 18`. Prześledzić wybór każdej z trzech gier w wersji 1551 i sprawdzić, czy wspólny loader da się zastąpić sektorowym U0. Jeden D64 wystarczy. [Plus/4 World](https://plus4world.com/software/Spy_Collection) |
| Laser Squad II | Lokalny D64 ma startowy plik `B` z adresem ładowania `$0265`, pięć pozycji PRG z pełnymi łańcuchami po 80 bloków mimo rozmiaru 4 w katalogu oraz odwołanie do bloku `18/18`. Sprawdzić w VICE, czy po starcie dane idą po tych łańcuchach, oraz jak korzysta z nich wersja trenowana. Znane wydanie Onefile zawiera tylko Laser Platoon. [Wydanie dyskowe](https://plus4world.com/software/Laser_Squad_II), [Onefile](https://plus4world.com/software/Laser_Squad_II_Onefile) |
| Grand Prix Circuit | Jedna strona. Wydanie Ceekaya z opcjonalnym loaderem 1551 daje punkt zaczepienia. Sprawdzić pierwsze ładowanie trasy na D64. [Plus/4 World](https://plus4world.com/software/Grand_Prix_Circuit) |
| Goonies | Jedna strona, jest wydanie 1551. D64 wystarczy. Prześledzić przejście między planszami i ustalić, czy loader przyjmuje nazwy czy sektory. [Plus/4 World](https://plus4world.com/software/Goonies) |
| Gnome Ranger i Ingrid’s Back | Obie gry Level 9 są dwustronne. Najpierw porównać interfejsy odczytu grafiki i zapisu. D80 wystarczy na dwie strony sektorowe. Jeżeli oba obrazy używają tylko plików, można je scalić do D81 po sprawdzeniu duplikatów nazw. [Gnome Ranger](https://plus4world.com/software/Gnome_Ranger), [Ingrid’s Back](https://plus4world.com/software/Ingrids_Back) |
| Tass Times in Tonetown | Są dwie strony i udokumentowana wersja 1551. Zacząć od pozyskania i uruchomienia obu stron. Karta gry nie udostępnia obrazu. [Plus/4 World](https://plus4world.com/software/Tass_Times_In_Tonetown) |
| The Lands of Zador | Jest opcja `Fastloader = No`, która korzysta z KERNAL-a. Najpierw sprawdzić tę ścieżkę na TCBM2SD, a potem zmierzyć zysk z TCBMFAST. [Opis autora loadera](https://plus4world.powweb.com/forum/43994/Hardware) |
| Myth | Jednostronne preview, używa Fastload CMS. Zacząć od obrazu V6.4/C. W archiwum jest też wariant oznaczony jako uszkodzony. [Plus/4 World](https://plus4world.com/software/Myth) |
| Death Sector | Wersja dyskowa wymaga sprawdzenia, czy przejścia i zakończenie doczytują pliki. W archiwum są też wersje taśmowe i raport o działającej konfiguracji SD2IEC z JiffyDOS. [Plus/4 World](https://plus4world.com/software/Death_Sector) |

Próba sektorowa w Battle Chess jest punktem odniesienia dla Spy Collection i Laser Squad II. Jeżeli ślad pokaże odczyt plików, punktem odniesienia będzie loader `tcbm2sdloaderfast.asm` i przykład Turbo Outrun. Przejście na zwykły TCBM ma sens po ustaleniu ograniczeń miejsca w grze.

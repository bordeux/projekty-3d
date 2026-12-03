# Uchwyt rack 19" 1U na mały switch

Kaseta na switch keepLINK 8×2.5G + SFP+ (175 × 73 × 28 mm), przykręcana do lewej szyny szafy. Prawy koniec stoi nóżką na urządzeniu poniżej i opiera się wypustkami o fronty urządzeń nad i pod.

![Widok z przodu](v0.png)
![Widok od strony złącza](v1.png)

- switch wsuwa się od tyłu i blokuje dwoma kołkami, z przodu trzyma go ramka dookoła portów
- kaseta jest wyśrodkowana w pionie: po 4,5 mm szczeliny na powietrze nad i pod nią
- dno i dach w plastrze miodu (75 oczek 10 mm), okna w bocznych ściankach, tył otwarty
- w prawej ścianie dwa przelotowe rowki „jaskółczy ogon” na przyszły moduł

## Co wydrukować

| Plik | Sztuk | Wymiary na stole | Ułożenie |
|---|---|---|---|
| `uchwyt-switch.stl` | 1 | 209 × 52 mm, wysokość 86 mm | frontem na stole, jak w pliku |
| `kolek.stl` | 2 | Ø9 mm, wysokość 37 mm | łbem na stole |
| `zlacze-test.stl` | 1 (opcjonalnie) | 30 mm długości | jak w pliku |

- Podpory nie są potrzebne. Pliki STL są już obrócone do druku.
- Materiał: PETG.
- `zlacze-test.stl` to próbka męskiej strony złącza. Służy do sprawdzenia, czy wchodzi w rowki ciasno, ale bez siły.

## Co dokupić

- 2 śruby rack M6 z nakrętkami klatkowymi (nakrętki za szyną, śruba od przodu)
- opcjonalnie 2 śruby M5 × 40 z nakrętkami zamiast drukowanych kołków

## Jak złożyć

1. Na stole wsuń switch od tyłu do kasety, aż oprze się frontem o ramkę.
2. Włóż od góry dwa kołki w otwory tuż za tylną ścianką switcha.
3. Przyłóż uchwyt od przodu do lewej szyny. Wypustki na prawym końcu mają trafić na fronty urządzeń nad i pod, a nóżka stanąć na urządzeniu poniżej.
4. Przykręć kołnierz dwiema śrubami (górny i dolny otwór w 1U).

Kołków nie da się włożyć, gdy uchwyt jest już w szafie pod innym urządzeniem, dlatego switch montuje się na stole.

## Założenia do sprawdzenia przed drukiem

Te wartości są przyjęte ze zdjęć i standardu rack, nie z pomiaru:

| Parametr w `uchwyt.py` | Wartość | Co oznacza |
|---|---|---|
| `SW_SZER`, `SW_GL`, `SW_WYS` | 175 × 73 × 28 mm | wymiary switcha |
| `RAMKA_DOL`, `RAMKA_GORA`, `RAMKA_BOK` | 3 / 2 / 2 mm | ile ramka zachodzi na front switcha (nie może zasłonić Reset ani diod) |
| `BLACHA_SZYNY` | 2 mm | grubość blachy szyny; razem z kołnierzem 6 mm daje grubość wypustek 8 mm |
| `STOPKA` | 0,8 mm | szczelina między 1U a urządzeniem poniżej |
| `JO_LUZ` | 0,2 mm | luz złącza na stronę |

Wypustki zakładają, że urządzenia nad i pod są przykręcone od tyłu szyny, a ich front jest w płaszczyźnie tyłu szyny. Jeśli wypustka wyjdzie za gruba, odepchnie prawy koniec do przodu; lepiej, żeby była minimalnie za cienka.

## Złącze na przyszły moduł

- Dwa rowki w prawej ścianie: 5 mm szerokości przy powierzchni, 8 mm w głębi, 4 mm głębokości, osie 4,5 mm od dna i dachu kasety.
- Rowki są przelotowe, moduł można wsunąć od przodu albo od tyłu. Ogranicznik musi mieć sam moduł.
- Ciężki moduł powinien mieć własną nóżkę albo ucho do prawej szyny; samo złącze nie utrzyma go na wsporniku z jednej strony.

## Moduł na UniFi Flex Mini 2.5G

![Uchwyt z modułem](flex0.png)

- Plik `modul-flex-mini.stl`, 1 sztuka, na stole 134 × 52 mm, wysokość 102 mm, frontem na stole, bez podpór. Do tego 2 × `kolek.stl` (te same co w uchwycie).
- Wymiary switcha (117,1 × 90 × 21,2 mm) i położenie portów pochodzą z modelu STEP producenta.
- Moduł wsuwa się od przodu w rowki uchwytu. W głąb blokują go własne wypustki oparte o urządzenia nad i pod, do przodu trzyma tylko tarcie złącza.
- Prawa ściana modułu ma takie same rowki, nóżkę i wypustki jak uchwyt, więc można dopiąć kolejny moduł.
- Razem z uchwytem zestaw sięga 323 mm od lewej szyny (z 450 mm światła szafy).
- Generowanie: `freecadcmd modul-flex-mini.py`. Parametry wspólne ze złączem muszą być takie same jak w `uchwyt.py`.

## Ograniczenia

- Projekt był sprawdzony tylko jako poprawna bryła. Ta wersja nie była jeszcze w slicerze ani wydrukowana.
- Uchwyt wisi na jednej szynie; sztywność prawego końca zależy od nóżki i wypustek, czyli od urządzeń obok.
- Dolna wypustka zasłania ok. 10 mm szerokości frontu urządzenia poniżej.

## Zmiana wymiarów

Wszystkie wymiary są parametrami na początku `uchwyt.py`. `STRONA = "prawa"` daje wersję lustrzaną na prawą szynę. Po zmianie wygeneruj pliki ponownie:

```
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd uchwyt.py
```

`uchwyt-switch.step` zawiera uchwyt w pozycji montażowej, do podglądu lub dalszej edycji w CAD.

# Stojak rack 19" 2U na telefony (device farm)

Telefony wsuwa się od przodu jak dyski, na dłuższym boku. Hub USB leży z przodu pośrodku, portami do góry.

![Podgląd](podglad.png)

- 10 kieszeni: po 4 w bocznych segmentach i 2 w środkowym, po bokach huba
- wymiary po złożeniu: 482,6 × 245,5 × 88 mm (2U)
- kieszeń: 14 mm szerokości, 78,7 mm wysokości, prowadnica 155 mm
- hub: Savio AK-88 (120 × 53 × 19 mm)
- rowek na kable w przednim progu (7,2 × 7,8 mm) z zaczepami między kieszeniami

## Co wydrukować

| Plik | Sztuk | Wymiary | Ułożenie na stole |
|---|---|---|---|
| `modul-telefony.stl` | 2 | 142 × 245,5 × 44 mm | podstawą w dół |
| `modul-hub.stl` | 1 | 142 × 245,5 × 44 mm | podstawą w dół |
| `ucho-lewe.stl` | 1 | 88 × 245,5 × 28 mm | płasko, jak w pliku |
| `ucho-prawe.stl` | 1 | 88 × 245,5 × 28 mm | płasko, jak w pliku |

![Ułożenie części na stole](druk-ulozenie.png)

Pliki STL są już zapisane w pozycji do druku, więc po wczytaniu do slicera nie trzeba ich obracać.

Wskazówki do druku:

- Części mają 245,5 mm przy stole 256 mm, więc drukuj bez brimu albo z wąskim.
- Podpory nie są potrzebne. Otwory na pręty drukują się poziomo jako krótkie mosty.
- Materiał: PETG. PLA może się odkształcać w ciepłej szafie.
- Wypełnienie 15% i 3–4 obrysy wystarczą. Uszy warto wydrukować z 4–5 obrysami, bo to one przenoszą ciężar na szyny.

## Co dokupić

- 3 pręty gwintowane M6 o długości 444–446 mm (dłuższe trzeba dociąć, bo nakrętki chowają się w uszach)
- 6 nakrętek M6
- 4 śruby rack M6 z nakrętkami klatkowymi
- do 7 kabli USB-A do telefonów (tyle portów ma hub), 0,25–0,5 m, najlepiej cienkich

## Jak złożyć

Animacja kolejności składania: [`skladanie.mp4`](skladanie.mp4).

1. Włóż 3 nakrętki M6 w sześciokątne gniazda lewego ucha, od zewnętrznej strony.
2. Wkręć w nie 3 pręty od strony wewnętrznej, tak żeby koniec pręta nie wystawał poza nakrętkę.
3. Połóż lewe ucho prętami do góry i nawlecz kolejno: `modul-telefony`, `modul-hub`, `modul-telefony`. Wszystkie segmenty mają niski próg po tej samej stronie co kołnierz ucha (przód).
4. Nałóż prawe ucho i wkręć 3 nakrętki w okrągłe gniazda. Dokręć kluczem nasadowym 10 mm, z wyczuciem: segmenty mają się stykać, nie pękać.
5. Sprawdź, czy koniec pręta ani nakrętka nie wystają poza boczną ściankę ucha. Wystające zahaczą o szyny szafy.
6. Wsuń stojak do szafy i przykręć każde ucho dwiema śrubami rack (górny i dolny otwór fasolkowy).

Pręty: jeden z przodu w niskim progu (14,5 mm od frontu) i dwa z tyłu, za telefonami (188 i 237,5 mm od frontu).

## Hub i kable

- Połóż hub w gnieździe na środku, portami do góry, przodem opartym o próg. Krótki bok z zasilaniem i wejściem USB ma patrzeć do tyłu szafy.
- Telefon wsuwaj gniazdem USB do przodu. Kabel odpinasz z przodu i dopiero wtedy wyjmujesz telefon.
- Kable od portów huba sprowadź do rowka w przednim progu i poprowadź w lewo albo w prawo. Rowek mieści 4 kable o średnicy do ok. 3,5 mm na stronę.
- Między kieszeniami są zaczepy ze szczeliną 3,4 mm: wciśnij w nie kabel od góry. Kabel wychodzi z rowka do góry tuż przy swojej kieszeni, więc po odpięciu wtyczka zostaje na miejscu.
- Nadmiar kabla schowaj w wolnych pasach po bokach huba. Do kieszeni przy hubie wystarczą kable 0,25–0,3 m, do skrajnych 0,5 m.
- Wtyczka wystaje przed telefon o ok. 25–40 mm, czyli kilkanaście mm przed front szafy. Jeśli szafa ma drzwi blisko szyn, użyj kabli z wtyczką kątową.

![Rowek i zaczepy na kable](kable.png)

## Ograniczenia

- Telefon razem z etui może mieć najwyżej 78,7 mm szerokości (tyle zostaje między dnem kieszeni a urządzeniem nad stojakiem) i 13 mm grubości. Największe modele w etui (ok. 80–83 mm) wymagają wolnego miejsca nad stojakiem.
- Tablety się nie mieszczą.
- Stojak wisi tylko na przednich szynach. Nie był liczony dla obciążeń większych niż 10 telefonów i hub.
- Projekt nie był jeszcze sprawdzony w slicerze ani wydrukowany; pierwszą część warto przymierzyć przed drukiem pozostałych.

## Zmiana wymiarów

Wszystkie wymiary są parametrami na początku `stojak.py` (m.in. `SZCZELINA`, `KIESZENIE`, `COFNIECIE`, `WYS_U`, wymiary huba). Po zmianie wygeneruj pliki ponownie:

```
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd stojak.py
```

`zlozenie.step` zawiera całość złożoną, do podglądu lub dalszej edycji w CAD.

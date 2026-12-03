# Półka rack 19" 2U z rowkami na moduły

Półka 2U z czterech części nawleczonych na trzy pręty M6: dwa uszy i dwa blaty. W blacie jest 17 rowków „jaskółczy ogon” o długości 40 mm od frontu. Moduły wsuwa się w nie od przodu, a koniec rowka je zatrzymuje.

![Podgląd](podglad.png)
![Części rozsunięte, pręty M6](prety.png)

- uszy są osobnymi częściami; całość ściągają trzy pręty gwintowane M6 przez całą szerokość (przód, środek, tył)
- na każdym styku pióro i wpust, które ustawiają części w jednej płaszczyźnie; pióra są tylko na blatach, uszy mają wpusty; pióro jest przerwane w miejscu środkowego pręta
- głębokość 200 mm, szerokość blatu między uszami 425 mm, wysokość nad blatem 74 mm
- rowki co 25 mm, 40 mm długości; koniec rowka jest ogranicznikiem modułu
- za rowkami blat w plastrze miodu: 262 przelotowe oczka 10 mm, na przewiew od dołu
- blat ma pełne 14 mm tylko nad prętami, pod rowkami i przy stykach; reszta to panel 4 mm z żebrami od spodu
- profil rowka taki sam jak w złączu uchwytu switcha: 5 mm przy powierzchni, 8 mm w głębi, 4 mm głębokości

## Co wydrukować

| Plik | Sztuk | Wymiary na stole | Ułożenie |
|---|---|---|---|
| `blat-lewy.stl` | 1 | 217 × 200 mm, wysokość 14 mm | do góry dnem (górna powierzchnia na stole), jak w pliku |
| `blat-prawy.stl` | 1 | 215 × 200 mm, wysokość 14 mm | do góry dnem (górna powierzchnia na stole), jak w pliku |
| `ucho-lewe.stl` | 1 | 88 × 200 mm, wysokość 29 mm | na płasko, wewnętrzną stroną na stole, jak w pliku |
| `ucho-prawe.stl` | 1 | 88 × 200 mm, wysokość 29 mm | na płasko, wewnętrzną stroną na stole, jak w pliku |
| `wpust-test.stl` | 1 (najpierw) | 50 × 40 mm, wysokość 7 mm | wpustami do góry, jak w pliku |

- Podpory nie są potrzebne. Pióra i wpusty mają skosy 45°, otwory na pręty drukują się poziomo.
- Blaty drukuje się do góry dnem, żeby żebra od spodu rosły w górę. Dna rowków wychodzą wtedy jako mosty 8 mm.
- Objętość brył: blat 241 cm³ (było 391), ucho 132 cm³ (pełna ścianka; okno odchudzające włącza `OKNO_UCHA`). Rzeczywiste zużycie zależy od wypełnienia i liczby obrysów.
- Blaty nie są identyczne: lewy ma pióra z obu stron, prawy wpust od strony środka i pióro od strony ucha.
- Materiał: PETG. Uszy warto dać z 4–5 obrysami, bo przenoszą cały ciężar na szyny.
- Zacznij od `wpust-test.stl` i jednego blatu, żeby sprawdzić pasowanie wpustu, zanim wydrukujesz resztę.

## Co dokupić

- 3 pręty gwintowane M6 o długości 444–446 mm (tak samo jak w stojaku na telefony)
- 6 nakrętek M6
- 4 śruby rack M6 z nakrętkami klatkowymi (po 2 na ucho; każde ucho ma 4 otwory do wyboru)

## Jak złożyć

1. Włóż 3 nakrętki M6 w sześciokątne gniazda lewego ucha (od zewnętrznej strony) i wkręć w nie pręty, tak żeby koniec pręta nie wystawał poza nakrętkę.
2. Nawlecz kolejno: `blat-lewy`, `blat-prawy`, `ucho-prawe`. Na każdym styku pióro ma wejść we wpust.
3. Nakręć 3 nakrętki w okrągłe gniazda prawego ucha i dokręć nasadką 10 mm, z wyczuciem. Pręt ani nakrętka nie mogą wystawać poza boczną ściankę ucha, bo zahaczą o szynę.
4. Wsuń półkę do szafy i przykręć każde ucho dwiema śrubami.

Pręty: przedni 14,5 mm od frontu (pod rowkami), środkowy 104 mm, tylny 6 mm od tylnej krawędzi; wszystkie 5,5 mm nad spodem. Nad środkowym i tylnym prętem biegną belki pełnej grubości.

![Spód półki](spod.png)

## Jak projektować moduły

![Rowki i próbka modułu](rowki.png)

- Spód modułu ma wpusty o profilu z `wpust-test.stl`: luz 0,2 mm na stronę (`JO_LUZ`), rozstaw 25 mm lub jego wielokrotność.
- Rowki są w osiach: środek półki ± n × 25 mm, n od 0 do 8. Środkowy rowek leży na styku blatów.
- Moduł leży na blacie. Wpusty tylko pilnują, żeby nie przesuwał się na boki ani w głąb.
- Rowki mają 40 mm (`ROWEK_DL`). Wpusty modułu zaczynają się na jego froncie i mają 39,5 mm, wtedy moduł zatrzymuje się zlicowany z frontem półki.
- Do przodu moduł trzyma tylko tarcie wpustów.
- Moduł drukowany frontem na stole (jak kasety switchy) ma wpusty wzdłuż osi druku, bez podpór.
- Moduł może mieć najwyżej 74 mm wysokości i 425 mm szerokości.
- Żeby korzystać z przewiewu, moduł powinien mieć otwarte albo ażurowe dno.

## Moduł na mini PC (114 × 106 × 44 mm)

![Moduł na mini PC](minipc.png)
![Kołki z tyłu](minipc-tyl.png)

- Plik `modul-minipc.stl`, 1 sztuka, na stole 122 × 54 mm, wysokość 119 mm, frontem na stole, bez podpór. Do tego 2 × `kolek-minipc.stl` (łbem na stole).
- Mini PC wsuwa się do kasety od tyłu, aż oprze się frontem o ramkę. Dwa kołki włożone od góry za tylną ścianką blokują go od tyłu.
- Moduł ma trzy wpusty co 50 mm i zajmuje 5 podziałek (125 mm). Wsuwa się go od przodu do końca rowków; front jest wtedy zlicowany z frontem półki.
- Nad modułem zostaje 23,5 mm.
- Ramka zachodzi 2 mm na każdą krawędź frontu mini PC (`RAMKA_DOL`, `RAMKA_GORA`, `RAMKA_BOK`). Przyjęte: front ma 114 mm szerokości, głębokość 106 mm.
- Generowanie: `freecadcmd modul-minipc.py`. Parametry wspólne z półką muszą być takie same jak w `polka.py`.

## Ograniczenia

- Projekt był sprawdzony tylko jako poprawna bryła i brak kolizji między częściami. Nie był w slicerze ani wydrukowany.
- Półka wisi tylko na przednich szynach. Blaty trzymają się uszu wyłącznie na trzech prętach i piórach, więc pręty muszą być dokręcone. Nośność nie była liczona.
- Nad otworem przedniego pręta zostaje 1,2 mm ścianki do dna rowka. To najcieńsze miejsce w modelu.
- Panel między belkami ma tylko 4 mm i jest podziurkowany. Ciężar niosą belki z prętami, więc moduł powinien leżeć co najmniej na dwóch belkach (pas z rowkami sięga 46 mm, środkowa belka jest 96–112 mm od frontu, tylna od 187 mm).
- Istniejące kasety 1U (uchwyt switcha, moduł Flex Mini) nie mają wpustów od spodu i do tej półki nie pasują bez przeróbki.

## Zmiana wymiarów

Wszystkie wymiary są parametrami na początku `polka.py` (m.in. `GL`, `BLAT`, `PODZIALKA`, `PRETY_Y`, `PANEL_GR`, `HEX`, `OKNO_UCHA`). Po zmianie wygeneruj pliki ponownie:

```
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd polka.py
```

`polka.step` zawiera wszystkie części złożone, do podglądu lub dalszej edycji w CAD.

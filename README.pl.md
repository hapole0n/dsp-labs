[English](README.md) | Polski

# dsp-labs

![Koło przed kamerą, która robi 10 zdjęć na sekundę. Koło cały czas przyspiesza, a na filmie zwalnia, kręci się wstecz i staje. Obok prędkość prawdziwa i widziana, próbki i widmo](docs/assets/banner.webp)

[![CI](https://github.com/hapole0n/dsp-labs/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/dsp-labs/actions/workflows/ci.yml)
[![Licencja: MIT](https://img.shields.io/badge/licencja-MIT-000080)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-008080)

Wiosną 2024 roku oddałem siedem sprawozdań z laboratorium cyfrowego przetwarzania sygnałów. Teraz 39 ich stwierdzeń ma po jednym doświadczeniu: 12 było dobrych, 11 częściowo dobrych, a 16 złych. Wszystko tutaj to symulacja, niczego nie mierzono na sprzęcie.

| Co napisałem w sprawozdaniach w 2024 roku | Co pokazuje doświadczenie |
|---|---|
| "wraz ze wzrostem częstotliwości składowych sygnału ... widmo po próbkowaniu zaczyna nakładać się na siebie" | W każdej próbie był tylko jeden ton. Powyżej połowy częstotliwości próbkowania wraca jako wolniejszy. Na filmie u góry 9 obrotów na sekundę wygląda jak 1 obrót wstecz, przy 10 koło stoi, a 11 wygląda jak 1. |
| "Zwiększenie długości okna ... poszerza główny listek widma" | Listek się zwęża: 0,0354 dla 50 próbek, 0,0177 dla 100, 0,0089 dla 200. Widać to też na wykresach w sprawozdaniu: 0,0352; 0,0176; 0,0088. |
| "Odpowiedni filtr pozwala wyodrębnić składowe o pożądanych częstotliwościach" | Trzy ostatnie filtry z tego samego sprawozdania wzmacniają, jeden z nich 95 milionów razy. W sprawozdaniu jest ten wykres i ani słowa o nim. |

Film z kołem ma 10 klatek na sekundę, więc sam pobiera próbki. Na każdej klatce koło jest tam, gdzie jest naprawdę. Kołpak to cebularz, placek z cebulą z Lublina. Nic się na nim nie powtarza. Koło z pięcioma równymi szprychami wyglądałoby tak samo już po jednej piątej obrotu i kierunek zgubiłby się dużo wcześniej.

Własne liczby można sprawdzić na stronie [docs/index.html](docs/index.html): po sklonowaniu repozytorium wystarczy otworzyć ją w przeglądarce, bez żadnej instalacji. Są na niej dwa suwaki, koło, próbki i widmo.

## Dłuższe okno

![Okno rośnie z 50 do 200 próbek. Dwa tony, które były w widmie jednym pikiem, rozdzielają się na dwa](docs/assets/window.webp)

Dwa tony leżą blisko siebie. Z 50 próbek powstaje w widmie jeden pik, z 200 próbek dwa, bo główny listek okna zrobił się cztery razy węższy. (Film liczy dwa, gdy zagłębienie między nimi przekracza 30%.) Najwyższy listek boczny prawie się nie zmienia: ma -13,25 dB dla 50 próbek i -13,26 dB dla 200. Żeby go obniżyć, trzeba zmienić kształt okna: okno Hanna ma -31,5 dB, a jego główny listek jest około 1,6 raza szerszy.

## Filtr, który wzmacnia 95 milionów razy

![Ton 1 V przechodzi przez kolejne częstotliwości. Trzy mierniki pokazują, co wychodzi z trzech filtrów: 317 V, 290 V i 94,75 miliona woltów](docs/assets/filter.webp)

Ostatnie filtry w moim sprawozdaniu z laboratorium 8 powstały metodą Parksa-McClellana. Pierwszy z nich, w MATLAB-ie `firpm(200, [0 0.36 0.44 1], [0 1 1 0])`, miał być filtrem pasmowoprzepustowym. Na pierwszej liście są częstotliwości, gdzie 1 to połowa częstotliwości próbkowania, a na drugiej wzmocnienia. Metoda czyta je parami. To wywołanie zamawia więc wzmocnienie, które od 0 do 900 Hz rośnie od 0 do 1, a od 1100 do 2500 Hz spada od 1 do 0. O odcinku od 900 do 1100 Hz, jedynym, który filtr miał przepuścić, nie mówi nic.

Metoda zmniejsza największy błąd w obu pasmach tak bardzo, jak się da. Dochodzi do 0,0024. W przerwie między pasmami wzmocnienie rośnie do 317, bo nic w wywołaniu tego nie zabrania. Gdy przerwa jest od 900 do 1300 Hz, wzmocnienie rośnie do 95 milionów.

Tak wygląda wykres ze sprawozdania z 2024 roku. Po prawej jest wzmocnienie, a oś kończy się na 100 milionach:

![Wykres z MATLAB-a ze sprawozdania z czerwca 2024: odpowiedź impulsowa w milionach, wzmocnienie do 160 dB, wzmocnienie do 94 milionów](coursework/lab8/task10_036_052.png)

| Przerwa | Największe wzmocnienie w sprawozdaniu | Tutaj |
|---|---:|---:|
| od 900 do 1100 Hz | 317 | 317,4 |
| od 1100 do 1300 Hz | 290 | 290,4 |
| od 900 do 1300 Hz | 94,5 miliona | 94,75 miliona |

Środkowa kolumna jest odczytana z wykresów, prawa jest policzona dla tych samych 200 częstotliwości. Wystarczy opisać wszystkie pasma i zostawić między nimi tylko wąskie przerwy:

![Wzmocnienie filtru z 2024 roku i filtru tego samego rzędu, w którym opisano wszystkie pasma](docs/assets/lab8.png)

Dla `[0 0.3 0.36 0.44 0.5 1]` i `[0 0 1 1 0 0]` największe wzmocnienie wynosi 1,00, a pasma zaporowe są na poziomie -101 dB.

## Laboratorium po laboratorium

W pliku [docs/claims.pl.md](docs/claims.pl.md) jest wszystkich 39 stwierdzeń z liczbami. Wypisuje je też polecenie `dsplab claims --pl`. Filmy z tej strony są w [wydaniu](https://github.com/hapole0n/dsp-labs/releases/tag/v1.0.0) jako mp4.

**Laboratorium 3, podstawowe sygnały.** Energia impulsu była policzona dobrze, 10,67. Moc już nie: średnią wzięto od -15 do 15 s, a impuls trwa od 10 do 22 s. W 30 s, w których mieści się cały impuls, moc wynosi 0,36, a nie 0,14.

![Impuls od 10 do 22 s i odcinek od -15 do 15 s, z którego policzono średnią w sprawozdaniu](docs/assets/lab3.png)

**Laboratorium 4, autokorelacja i splot.** Według sprawozdania trójkąt jest typowy dla szumu białego. Trójkąt bierze się ze stałej 10, do której dodano szum. Sam szum biały daje jeden prążek.

![Autokorelacja stałej, szumu białego i szumu jednorodnego ze średnią i bez niej](docs/assets/lab4.png)

Splot dwóch prostokątów był opisany dobrze: z 21 i 369 próbek wychodzi trapez o długości 389. Film pokazuje zadanie z 0,9^n i sześcioma jedynkami.

![Okno o długości sześciu próbek przesuwa się po malejącym sygnale wykładniczym, a suma iloczynów rysuje wynik](docs/assets/convolution.webp)

**Laboratorium 5, wygładzanie.** Wyższy stopień wielomianu i większy współczynnik wygładzania miały wygładzać lepiej, a wygładzają słabiej. Stopnie 2 i 3 to ten sam filtr.

![Filtr Savitzky'ego-Golaya stopnia 2 i 5 na zaszumionym impulsie oraz część szumu, która zostaje](docs/assets/lab5.png)

**Laboratorium 6, próbkowanie.** Sprawozdanie mówi, że przesunięcie fazowe zmienia amplitudę w widmie. Dla 1 Hz nie zmienia. Zmienia dla tonu o częstotliwości równej częstotliwości próbkowania, ale tam cztery z pięciu wykresów też były złe, bo fazę dodano tylko do rysowanej krzywej. W innym zadaniu do tonu dodano jego własny alias. Gdy faza między nimi wynosi 180 stopni, z dwóch pełnych tonów zostają w próbkach same zera.

![Amplituda w zależności od fazy dla jednego tonu i dla tonu dodanego do swojego aliasu](docs/assets/lab6.png)

**Laboratorium 7, transformata Fouriera.** Przeciek widma był wyjaśniony wielokrotnościami częstotliwości próbkowania. Tony 0,2 i 0,3 Hz nie przeciekają, choć żaden nie jest wielokrotnością 10 Hz: są wielokrotnościami 0,01 Hz, czyli odstępu linii widma.

![Widmo tonu 0,2 Hz z jedną linią i tonu 0,203 Hz z przeciekiem, bez okna Hanna i z nim](docs/assets/lab7b.png)

Harmoniczne fali prostokątnej miały być większe dla wypełnienia 20% niż dla 70%. Pierwsza i największa ma 0,374 wobec 0,515, a wśród pierwszych dziesięciu tylko trzecia i siódma są większe dla 20%.

![Harmoniczne fali prostokątnej o wypełnieniu 20% i 70% oraz sygnału trójkątnego i piłokształtnego](docs/assets/lab7a.png)

Sprawozdanie dobrze opisywało, że fala prostokątna po usunięciu harmonicznych się zaokrągla. Film pokazuje drogę odwrotną i dodaje je po kolei. Fala ma przerosty, a dokładanie harmonicznych ich nie usuwa: najwyższy punkt zostaje na 1,18.

![Obracające się okręgi składają się na falę prostokątną: 1, 2, 4, 8 i 16 harmonicznych](docs/assets/harmonics.webp)

## Skąd się biorą liczby

```mermaid
flowchart LR
    R[siedem sprawozdań z 2024 roku] --> C[claims.json: 39 stwierdzeń]
    C --> E[experiments.py: jedna funkcja na stwierdzenie]
    P[dsplab: Fourier, splot, filtry, próbkowanie] --> E
    E --> J[results.json]
    J --> D[docs/claims.pl.md]
    E --> F[filmy i wykresy]
```

Polecenie `dsplab results` wykonuje wszystkie doświadczenia w kilka sekund i zapisuje `results.json` i obie tabele. Transformaty, okna i filtry są napisane na podstawie wzorów, z numpy korzystają tylko przy działaniach na tablicach. Testy porównują je ze wzorami i z biblioteką scipy, a wyniki z 16 wartościami odczytanymi ze sprawozdań.

![Transformata 8 próbek: 12 mnożeń po kolei, a z definicji 64](docs/assets/butterfly.webp)

Szybka transformata potrzebuje dla 8 próbek 12 mnożeń zespolonych, a definicja 64. Dla 1024 próbek jest to 5120 wobec 1048576.

## Co poszło nie tak i co zmieniłem

| Gdzie | Błąd | Teraz |
|---|---|---|
| sprawozdanie, lab 8 | granice filtrów dokładnie na składowych: ton 900 Hz wychodzi o połowę mniejszy | granica pomiędzy nimi, 1000 Hz: wzmocnienie 1,00 dla 900 Hz i 0,001 dla 1100 Hz |
| sprawozdanie, lab 8 | "ilość próbek 5000" pod każdym wykresem | 5000 Hz to częstotliwość próbkowania, filtry mają od 37 do 201 współczynników |
| to repozytorium | projekt najbardziej skrajnego filtru mylił się w pasmach o ponad 2700. Trzy rundy poprawek zmniejszyły błąd w pasmach do mniej niż 0,5, ale największe wzmocnienie nadal zależało od procesora. MATLAB w 2024 roku miał ten sam kłopot, do około 68 dB obok przerwy | inna postać wzoru interpolacyjnego, która nie gubi cyfr w przerwie: błąd w pasmach jest najwyżej o 5% większy od projektowanego 0,0024, a wzmocnienie jest takie samo z procedurami OpenBLAS dla pięciu rodzajów procesorów |
| to repozytorium | wymiana punktów skrajnych kończyła się błędem, bo pomijała maksimum na brzegu pasma | po jednym punkcie z każdego odcinka o tym samym znaku |
| to repozytorium | okno prostokątne miało rzekomo najszersze pasmo przejścia, bo liczyły się też jego zafalowania | szerokość mierzona od wzmocnienia 0,9 do 0,1 |

## Uruchomienie

```bash
git clone https://github.com/hapole0n/dsp-labs
cd dsp-labs
python3 -m venv .venv && . .venv/bin/activate   # Windows: py -m venv .venv, potem .venv\Scripts\activate
pip install -e ".[dev]"
dsplab claims 7b --pl     # jedno laboratorium, bez numeru wszystkie 39 stwierdzeń
dsplab alias 9 10         # 9 Hz przy 10 próbkach na sekundę
dsplab filter bandpass 900 1100 --order 200
dsplab results
pytest
```

## Budowa

```text
src/dsplab/   signals, fourier, convolution, smoothing, sampling, windows, fir
              experiments.py i claims.json: stwierdzenia i to, co dla nich policzono
tests/        wzory, scipy, odczyty z 2024 roku, polecenia
notebooks/    najważniejsze doświadczenia z wykresami
coursework/   99 wykresów z MATLAB-a ze sprawozdań
docs/         39 stwierdzeń po polsku i po angielsku, obrazy, strona z suwakami
tools/        filmy i wykresy, rysowane zestawem z tools/style
```

## Ograniczenia

- Ocena stwierdzenia zależy od oceniającego. Obok niej w tabeli są liczby, więc można się z nią nie zgodzić. Zdania ogólne ("metoda jest użyteczna") i część uwag do pojedynczych wykresów są pominięte.
- W laboratorium 5 był sygnał z plików kursu. Tutaj zastępuje go obliczony ciąg impulsów, dlatego wykresy z tego laboratorium nie są powtórzone.
- Samych sprawozdań tu nie ma, skryptów z MATLAB-a też nie: zawierają materiały z kursu.
- Sygnały losowe mają stałe ziarno. Przy innym ziarnie zmienią się ostatnie cyfry w doświadczeniach z szumem.

## O projekcie

Przedmiot "Cyfrowe przetwarzanie sygnałów", czwarty semestr studiów inżynierskich na Politechnice Lubelskiej, wiosna 2024. Wykresy w `coursework/` zostały wycięte ze sprawozdań i dodane do gita w grudniu 2026, a każdy commit ma datę wysłania swojego sprawozdania. Wszystko inne ma datę dnia, w którym powstało.

Kod i obrazy: [MIT](LICENSE). Czcionki w `tools/style/fonts`: SIL Open Font License. Kontakt: mail@kropyva.com

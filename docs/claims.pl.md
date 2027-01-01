# 39 stwierdzeń ze sprawozdań, po kolei

[English](claims.md), powrót do [README](../README.pl.md)

Każde ma swoje doświadczenie: 12 było dobrych, 11 częściowo dobrych, a 16 złych. Słowa ze sprawozdań są cytowane. Pominięto zdania ogólne i część uwag do pojedynczych wykresów. Różnica 0 oznacza wartość poniżej 1e-12. Ten plik zapisuje polecenie `dsplab results`.

**dobrze**: zdanie jest prawdziwe, czasem z uwagą. **częściowo**: prawdziwa jest połowa zdania albo całe, ale tylko pod warunkiem, którego w nim nie ma. **źle**: liczby mówią co innego.

## Lab 3: Podstawowe sygnały

Sprawozdanie wysłane 25.03.2024.

| | Sprawozdanie z 2024 roku | Ocena | Doświadczenie |
|---|---|---|---|
| 3.1 | Przesunięcie sygnałów w czasie nie zmienia ich kształtu | **dobrze** | Wzór z t - 10 i te same próbki przesunięte o 10 s są zgodne, różnica wynosi 0. |
| 3.2 | k2(t) = -(t-2) \* heaviside(t-2) ... również rośnie | **źle** | Przez znak minus maleje: dla t = 5 drugi składnik ma wartość -3, a trzeci -1. Suma ma nachylenia 1, 0 i -1. |
| 3.3 | wykresy funkcji [puls i puls2] zostały przesunięte o 10 punktów w prawo | **częściowo** | Pierwszy tak. W rectpuls(t, 10) liczba 10 to szerokość: drugi impuls się poszerzył i został na środku, od -5 do 5. |
| 3.4 | pochodna zawiera impulsy w punktach, gdzie sygnał k ma skoki | **źle** | Ten sygnał nie ma skoków, między próbkami co 1 ms zmienia się najwyżej o 0,001. Jego pochodna wynosi 1 od 10 do 11 s i -1 od 21 do 22 s. |
| 3.5 | Energia sygnału k: 10.67 | **dobrze** | Suma po wszystkich próbkach daje 10,67. |
| 3.6 | Moc sygnału k: 0.14 | **źle** | Średnią policzono od -15 do 15 s, a sygnał trwa od 10 do 22 s: pominięto 59% energii. W 30 s, w których mieści się cały sygnał, średnia moc wynosi 0,36. |

## Lab 4: Autokorelacja i splot

Sprawozdanie wysłane 07.04.2024.

| | Sprawozdanie z 2024 roku | Ocena | Doświadczenie |
|---|---|---|---|
| 4.1 | typowy trójkątny kształt funkcji autokorelacji dla szumu białego ... wartości sygnału są niezależne w czasie | **źle** | Trójkąt bierze się ze stałej 10: bez żadnego szumu krzywa jest taka sama z dokładnością do 0,04%. Szum biały daje jeden prążek, wszystko obok niego nie przekracza 16% maksimum. |
| 4.2 | Skupienie się wokół wartości 10 z rozkładem bliskim normalnemu | **dobrze** | Średnia 10,00, odchylenie 0,052, w granicach jednego odchylenia leży 70% próbek (rozkład normalny ma 68%). |
| 4.3 | wysoką korelację sygnału [trójkątnego] z samym sobą w niewielkich przesunięciach | **dobrze** | 0,998 maksimum dla przesunięcia 1; 0,944 dla 5; 0,235 dla 25. |
| 4.4 | sygnał ma kształt trójkątny, najczęściej pojawiają się wartości w środku zakresu, a mniej na końcach | **źle** | Sygnał rośnie i maleje równomiernie, więc każda wartość występuje dokładnie 2 razy, a w środkowej połowie zakresu leży 26 z 50 próbek. |
| 4.5 | Wnioskowanie o niezależności próbek w sygnale gaussowskim jest możliwe dzięki obserwacji szybkiego spadku ... | **źle** | Ten sygnał to impuls ze wzoru, nic w nim nie jest losowe. Sąsiednie próbki są prawie równe (0,999 maksimum dla przesunięcia 1), a połowa maksimum wypada dopiero przy przesunięciu 26,6 próbki. |
| 4.6 | Histogram [impulsu Gaussa] jest symetryczny wokół wartości środkowej | **źle** | Impuls przez większość czasu jest bliski zera: 222 z 301 próbek leży w najniższym z 20 przedziałów, a 11 w najwyższym. |
| 4.7 | szum ten jest dobrze modelowany jako proces stacjonarny z niezależnymi próbkami | **dobrze** | Z pierwszych 100 przesunięć 98 mieści się w granicy 0,063 maksimum, dla próbek niezależnych oczekuje się około 95. |
| 4.8 | składowa stała nie wprowadza korelacji czasowej między próbkami sygnału | **częściowo** | Połowa się zgadza. Próbki pozostają niezależne: po odjęciu średniej wartość dla przesunięcia 1 wynosi -0,03. W autokorelacji liczonej bez odejmowania średniej stałą jednak widać: 0,74 maksimum. Program ze sprawozdania najpierw odjął średnią, więc jego wykres nie mógł tego pokazać. |
| 4.9 | Splot dwóch sygnałów prostokątnych różnej długości generuje sygnał o długości będącej sumą długości obu sygnałów minus jeden. Wynik splotu ma kształt trapezowy | **dobrze** | 21 i 369 próbek daje 389, z tego 349 na płaskim szczycie o wysokości 21. |
| 4.10 | Splot dwóch sygnałów wykładniczych ... kształt sygnału wynikowego jest również wykładniczy | **częściowo** | Tak to wygląda dla 10^n, które przerasta wszystko: iloraz sąsiednich wartości to 10,000. Dla dwóch malejących, 0,9^n i 0,76^n, wynik najpierw rośnie od 1 do 2,42 przy n = 5. |
| 4.11 | zmiana relatywnego położenia sygnałów wejściowych wpływa na formę sygnału wynikowego | **źle** | Tylko na jego położenie. Jedno wejście przesunięte o 7 próbek przesuwa wynik o 7, wartości różnią się o 0. |

## Lab 5: Filtry wygładzające

Sprawozdanie wysłane 21.05.2024.

| | Sprawozdanie z 2024 roku | Ocena | Doświadczenie |
|---|---|---|---|
| 5.1 | Zwiększenie wartości wskaźnika n ... prowadzi do lepszego wygładzenia sygnału, ale może powodować jego zniekształcenia | **dobrze** | Filtr Gaussa, n = 5, 20, 40, filtrowanie tam i z powrotem: zostaje 50, 23 i 16% szumu oraz 99, 86 i 63% wysokości wąskiego piku. |
| 5.2 | Zwiększenie ... stopnia wielomianu prowadzi do lepszego wygładzenia | **źle** | Wygładza słabiej. Przy 67 punktach stopień 2 zostawia 18% szumu, a stopień 5 już 23%. Stopnie 2 i 3 to ten sam filtr, różnica wynosi 0. |
| 5.3 | Zwiększenie ... współczynnika wygładzania skutkuje lepszym wygładzeniem | **źle** | Wygładza słabiej. We wzorze y[n] = a x[n] + (1 - a) y[n-1] współczynnik 0,01 zostawia 7% szumu, 0,1 zostawia 23%, a 0,3 aż 42%. |
| 5.4 | Filtr prostokątny ... może wprowadzać opóźnienia | **częściowo** | Użyta raz, średnia z 40 próbek spóźnia się o 19,5. Program ze sprawozdania filtrował tam i z powrotem (filtfilt), a wtedy opóźnienie wynosi 0. |
| 5.5 | [filtr medianowy] Dlugosc odpowiedzi impulsowej filtru = 50 | **źle** | Mediana nie ma odpowiedzi impulsowej: z impulsu o wysokości 1000 zostaje 0. Filtr nie jest liniowy, mediana sumy różni się od sumy median nawet o 254. |

## Lab 6: Próbkowanie

Sprawozdanie wysłane 12.05.2024.

| | Sprawozdanie z 2024 roku | Ocena | Doświadczenie |
|---|---|---|---|
| 6.1 | wraz ze wzrostem częstotliwości składowych sygnału (f1 i f2), widmo po próbkowaniu zaczyna nakładać się na siebie | **częściowo** | W każdej próbie był jeden ton: jego linia i lustrzane odbicie tylko zbliżają się do siebie, spotykają się na 5 Hz i mijają. Powyżej 5 Hz próbki pokazują wolniejszy ton. Przy 10 próbkach na sekundę 9 Hz wygląda jak 1 Hz obracający się wstecz (-1), 10 Hz stoi (0), a 11 Hz wygląda jak 1 Hz. |
| 6.2 | Zadanie 2 pokazało, że aliasing można zniwelować poprzez zwiększenie częstotliwości próbkowania | **częściowo** | Zasada jest prawdziwa, ale zadanie 2 jej nie pokazało: wszystkie pięć prób miało 10 próbek na sekundę. Ton 9 Hz widać na 1 Hz przy 10, na 6 Hz przy 15 i na 9 Hz przy 20, i dopiero wtedy interpolacja sinc go odtwarza (błąd 0,00, przy 15 próbkach 1,91). |
| 6.3 | przesunięcie fazowe nie wpływa na częstotliwości, na których pojawiają się repliki widma, ale zmienia ich amplitudę | **częściowo** | Dla 1 Hz linia ma wysokość 0,50 przy każdej fazie. Amplituda zmienia się tylko dla wielokrotności połowy częstotliwości próbkowania, jak w zadaniu 3 dla 10 Hz: 0,87; 0,81; 0,71; 0,50 i 0,00 dla 30, 36, 45, 60 i 90 stopni. Cztery z pięciu wykresów ze sprawozdania pokazują 1,00, bo fazę dodano tylko do rysowanej krzywej. |
| 6.4 | Zadanie 4 pokazało, że modulacja sygnału wpływa na widmo po próbkowaniu | **źle** | Niczego nie modulowano: dodano ton 1 Hz i jego alias 9 Hz. W próbkach to ten sam ton, więc o sumie decyduje faza: linie 0,71 i 0,97 dla 90 i 30 stopni, jak na wykresach ze sprawozdania. Przy 180 stopniach z dwóch pełnych tonów zostają próbki równe 0. |
| 6.5 | Próbkowanie sygnałów z częstotliwością niższą niż dwukrotność najwyższej częstotliwości składowej prowadzi do aliasingu, który uniemożliwia odtworzenie oryginalnego sygnału | **dobrze** | Przy 10 próbkach na sekundę próbki 1 Hz i 9 Hz różnią się o 0, nie da się ich odróżnić. Dokładnie dwa razy więcej też nie wystarcza: sinus 5 Hz daje próbki równe 0, a cosinus 1. |

## Lab 7a: DFT, część 1

Sprawozdanie wysłane 21.05.2024.

| | Sprawozdanie z 2024 roku | Ocena | Doświadczenie |
|---|---|---|---|
| 7a.1 | Dla sygnału o jednym okresie widmo jest ciągłe, a dla sygnału o 10 okresach widoczne są wyraźne piki | **częściowo** | Oba widma mają 500 linii co 0,02 Hz. Niezerowych jest 250 dla jednego okresu i 25 dla dziesięciu, więc przy jednym okresie linie po prostu stoją gęściej. Pierwsza harmoniczna ma w obu 0,637. |
| 7a.2 | Dla wypełnienia 20% amplitudy harmonicznych są większe niż dla wypełnienia 70% | **źle** | Pierwsza harmoniczna ma 0,374 dla 20% i 0,515 dla 70%, moc wszystkich harmonicznych 0,64 i 0,84. Z pierwszych dziesięciu tylko 2 są większe dla 20%. |
| 7a.3 | Dla sygnału o wypełnieniu 0,5 (symetryczny) amplitudy harmonicznych są mniejsze niż dla ... (piłokształtny) | **częściowo** | Od drugiej harmonicznej tak: 0 i 0,159; 0,045 i 0,106. Pierwsza jest większa, 0,405 wobec 0,318, a moc jest taka sama, 0,33. |
| 7a.4 | Im więcej harmonicznych zostanie usuniętych, tym bardziej sygnał traci swoje charakterystyczne cechy | **dobrze** | Z samą pierwszą harmoniczną zostaje sinus o wysokości 1,27. Po drodze fala prostokątna o wysokości 1 ma przerosty: 1,19 z harmonicznymi do 13, 1,20 z pierwszą i trzecią. |

## Lab 7b: DFT, część 2

Sprawozdanie wysłane 03.06.2024.

| | Sprawozdanie z 2024 roku | Ocena | Doświadczenie |
|---|---|---|---|
| 7b.1 | Zmniejszenie liczby próbek przy stałej liczbie okresów ... widmo staje się szersze, a piki mniej wyraźne | **częściowo** | Szersze na osi tak: odstęp linii to 0,01 i 0,02 Hz. Piki są tak samo wyraźne: mają 0,637 dla 1000 próbek i 0,637 dla 500, a linie obok nich 0. |
| 7b.2 | Przeciek widma jest bardziej zauważalny, gdy częstotliwość sygnału nie jest całkowitą wielokrotnością częstotliwości próbkowania | **źle** | Żaden z czterech tonów nie jest wielokrotnością 10 Hz. Liczy się odstęp linii, 10 Hz / 1000 próbek = 0,01 Hz: 0,2 i 0,3 Hz pasują i pozostałe linie mają 0, a dla 0,203 Hz ponad 1% piku ma 50 innych linii, dla 0,303 Hz 60. |
| 7b.3 | Sygnał składający się z dwóch sinusoid o zbliżonych częstotliwościach może wykazywać przeciek ... utrudniając ich rozróżnienie | **dobrze** | Prawda, ale 0,8 i 0,403 Hz ze sprawozdania dzieli 40 linii. Trudniejszy przypadek: ton 100 razy słabszy i odległy o 8,5 linii ginie w przecieku (0,026 obok, 0,016 na jego linii), a z oknem Hanna go widać (0,001 i 0,005). |
| 7b.4 | Zwiększenie długości okna funkcji okna zmniejsza przeciek widma, ale także poszerza główny listek widma | **źle** | Główny listek się zwęża. Dla 50, 100 i 200 próbek okna prostokątnego ma szerokość 0,0354; 0,0177 i 0,0089 (1 to połowa częstotliwości próbkowania), a najwyższy listek boczny prawie się nie zmienia, -13,25 dB i -13,26 dB. Tak samo jest na wykresach ze sprawozdania: szerokości to 0,0352; 0,0176 i 0,0088, a współczynnik przecieku to 9,25; 9,26 i 9,26%. |

## Lab 8: Filtry FIR

Sprawozdanie wysłane 10.06.2024.

| | Sprawozdanie z 2024 roku | Ocena | Doświadczenie |
|---|---|---|---|
| 8.1 | Krótsze filtry mają szersze pasmo [przejścia] | **dobrze** | Wzmocnienie filtru dolnoprzepustowego spada z 0,9 do 0,1 na odcinku 253 Hz dla rzędu 36, 76 Hz dla 120 i 46 Hz dla 200. |
| 8.2 | Okna o większym tłumieniu (np. Czebyszewa) dają lepszą selektywność, ale szersze pasmo przejścia | **dobrze** | Prawda z jednym wyjątkiem, a żaden program ze sprawozdania nie zmienia okna. Prostokątne, Hanna, Hamminga, Blackmana: -21, -44, -54 i -75 dB w paśmie zaporowym, 36, 81, 76 i 99 Hz przejścia. Okno Hamminga tłumi mocniej niż Hanna, a przejście ma węższe. |
| 8.3 | Odpowiedni filtr pozwala wyodrębnić składowe o pożądanych częstotliwościach | **częściowo** | Granice filtrów leżały na samych składowych: przy granicy 900 Hz wzmocnienie dla 900 Hz wynosi 0,50. Przy granicy pomiędzy nimi, 1000 Hz, jest to 1,00 dla 900 Hz i 0,001 dla 1100 Hz. Trzy ostatnie filtry ze sprawozdania zamiast tego wzmacniają: 317 razy przy 1000 Hz, 290 razy przy 1200 Hz i około 95 milionów razy przy 1100 Hz. Wykresy ze sprawozdania to pokazują, tekst o tym nie wspomina. |
| 8.4 | Ilość próbek 5000 | **źle** | 5000 to częstotliwość próbkowania w Hz. Filtry mają od 37 do 201 współczynników. |

# „Airbnb“ nakties kainos ir atsiliepimų sezoniškumas penkiuose miestuose

Mokomoji [Vaivos projekto](https://github.com/vaivakas/airbnb-projektas/tree/17166a653b06794558044e864d4651dfa19ccdf6) peržiūra. Pakeitimus parengė „OpenAI Codex“. Originalas ir šios versijos pakeitimai atskirti „Git“ istorijoje.

## Klausimas

Kaip skiriasi trumpų viešnagių nakties kainos Rygoje, Lisabonoje, Atėnuose, Vienoje ir Barselonoje? Kuriuose miestuose atsiliepimų skaičius per metus svyruoja labiausiai? Skirtingos viešnagių trukmės gali pakeisti net to paties miesto kainų medianą, todėl svarbu išsiaiškinti, ką lyginame.

## Duomenys

Šaltinis – [Inside Airbnb](https://insideairbnb.com/get-the-data/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Duomenys išvalyti, susieti ir apibendrinti. Datos ir failų keliai saugomi [miestų sąraše](src/download.py).

| Miestas | Rinkinio data | Skelbimai | Atsiliepimai | Kainų palyginimui | Mediana už naktį |
|---|---|---:|---:|---:|---:|
| Ryga | 2026-09-25 | 3 420 | 189 269 | 2 863 | 71 € |
| Lisabona | 2026-09-19 | 25 020 | 1 950 076 | 21 130 | 143 € |
| Atėnai | 2026-09-22 | 15 134 | 986 851 | 14 101 | 112 € |
| Viena | 2026-09-17 | 12 982 | 650 325 | 8 626 | 132 € |
| Barselona | 2026-09-17 | 15 236 | 1 127 248 | 7 930 | 251,10 € |

## Kaip paleisti

Reikia [Git](https://git-scm.com/) ir [uv](https://docs.astral.sh/uv/). Jei turite failą `airbnb.bundle`, jo aplanke vykdykite šias komandas.

```sh
git clone -b perziura airbnb.bundle airbnb-projektas
cd airbnb-projektas
uv run --locked python src/run_all.py
```

Jei išskleidėte ZIP, projekto aplanke pakanka paskutinės komandos. Ji paruošia „Python 3.13“ aplinką pagal `uv.lock`, patikrina valymo pavyzdžius, atsisiunčia apie 156 MB, sukuria lenteles, įvykdo kokybės sąsiuvinį ir atnaujina paveikslus. Pirmą kartą reikia interneto. Pradiniai duomenys ir sugeneruotos CSV lentelės į „Git“ neįtraukiami.

- [download.py](src/download.py) kiekvienam miestui atsisiunčia `listings.csv.gz`, `reviews.csv` ir `neighbourhoods.geojson`. To paties miesto ir datos failų pakartotinai nesiunčia.
- [cleaning.py](src/cleaning.py) pateikia valymo funkcijas su patikrinamais pavyzdžiais.
- [prepare.py](src/prepare.py) išsaugo `data/processed/listings.csv` (skelbimai) ir `reviews_monthly.csv` (miestų mėnesių suvestinė).
- [figures.py](src/figures.py) skaito šias dvi lenteles. Naujam tų pačių metų euro zonos miestui su tokia pačia duomenų schema pakanka eilutės sąraše `CITIES`. Atnaujinus duomenis reikia peržiūrėti ir šiame tekste pateiktus skaičius.

## Rezultatai

![Nakties kainų pasiskirstymas](figures/1_kainos.png)

Lyginant 1–27 naktų pasiūlymus, Barselonos kainos mediana siekia 251,10 €, Rygos – 71 €. Kiekvienas skelbimas skaičiuojamas vieną kartą, kad daugiau atsiliepimų turintys būstai neturėtų didesnio svorio.

![Mėnesio atsiliepimų skaičius](figures/6_menesiai.png)

2023–2025 m. Lisabonos rinkinyje suskaičiuoti 883 906 atsiliepimai, Rygos – 97 686. Vienodas ašių mastelis padeda palyginti apimtį.

![Atsiliepimų sezoniškumo indeksas](figures/2_sezonai_skaidrei.png)

Kiekvieno miesto mėnesio atsiliepimų skaičius dalijamas iš tų metų mėnesio vidurkio ir dauginamas iš 100. Suvidurkinus 2023–2025 m. to paties mėnesio indeksus, Rygoje aukščiausias indeksas tenka rugpjūčiui, Vienoje – gruodžiui. [Versija straipsniui, 183 mm PDF](figures/2_sezonai_straipsniui.pdf).

![Rajonų reitingas pagal nakties kainos medianą](figures/3_rajonai.png)

Iš kiekvieno miesto atrinkti trys didžiausią medianą turintys rajonai su bent 50 palyginamų skelbimų. Visų trijų Barselonos rajonų medianos viršija 300 €.

![Skelbimų vietos vienodu masteliu](figures/4_zemelapiai.png)

Per 2 km nuo taško, kurį nusako skelbimų platumos ir ilgumos medianos, yra 77 % Rygos ir 26 % Vienos skelbimų. Procentai skaičiuoti iš visų to miesto skelbimų su koordinatėmis, įskaitant esančius už parodyto ploto.

Papildomas [2016–2025 m. atsiliepimų grafikas](figures/5_istorija.png) parodo pokytį, palyginti su 2019 m.

## Išvados

- Barselonos trumpų viešnagių nakties kainos mediana maždaug 3,5 karto didesnė nei Rygos.
- Įtraukus ir bent 28 naktų viešnages, Barselonos mediana sumažėja iki 190 €. Apie 36 % patikrintų šio miesto pasiūlymų po kainos ribų patikros yra tokios trukmės.
- Aukščiausio ir žemiausio mėnesio indekso santykis didžiausias Atėnuose (3,0), mažiausias Barselonoje (1,4).
- Šiame rinkinyje 2020 m. atsiliepimų sumažėjo visuose penkiuose miestuose. Palyginti su 2019 m., sumažėjimas siekė nuo 45 % Rygoje iki 71 % Barselonoje.

## Duomenų problemos

[Duomenų kokybės sąsiuvinyje](notebooks/01_quality.ipynb) pateikti miestų patikrinimai, sprendimų lentelė, sujungimo rezultatai ir stulpelių aprašai.

Iš 71 792 skelbimų 10 171 neturėjo kainos. Dar 149 įrašuose su kaina trūko valiutos, o 32 buvo nurodyta EUR, bet trūko patvirtinančios nakties kainos. Į palyginimą patenka tik sutampančios EUR kainos, didesnės už 0 € ir neviršijančios 10 000 €. Viršutinę ribą viršijo 13 skelbimų. Iš 61 427 taip atrinktų skelbimų 6 777 buvo skirti bent 28 naktims. Lieka **54 650** trumpų viešnagių pasiūlymų.

Visi skelbimai lieka bendroje lentelėje. 10 307 skelbimai neturėjo atsiliepimų. Visiems 4 903 769 atsiliepimams rastas atitinkamas skelbimas. Į suvestines nepatenka šeimininkų vardai, aprašymai ir nuotraukų nuorodos.

## Apribojimai

- Pasiūlyta kaina gali skirtis nuo sumokėtos. Miestuose skiriasi būstų tipai, dydžiai, pasiūlymų datos ir viešnagių trukmės. Vienos duomenų laidos nepakanka pigiausiam kelionės mėnesiui nustatyti.
- Atsiliepimo data gali skirtis nuo viešnagės datos. Atsiliepimą palieka tik dalis svečių. Istorija apima tik rinkinyje likusius skelbimus, todėl visos rinkos pokyčio krypties ir dydžio iš šių skaičių nustatyti negalima.
- Koordinatės apytikslės. Kai kurie rinkiniai apima apylinkes, pavyzdžiui, Lisabonos rinkinyje yra Kaskaišas.
- Senos „Inside Airbnb“ nuorodos gali nustoti veikti. Pakeitus rinkinio datą pasikeis ir rezultatai.

## DI naudojimas

[Ankstesniame originalo README](https://github.com/vaivakas/airbnb-projektas/blob/fa85e691f5924a38896383df3bc292238ae78380/README.md) nurodyta, kad „Claude“ parengė kodą, kokybės ataskaitą, paveikslus ir tekstą. Šios mokomosios versijos patikrą, kodo bei sąsiuvinio pakeitimus, grafikų atnaujinimą ir tekstą parengė „OpenAI Codex“. Studentės savarankiško indėlio iš saugyklos nustatyti negalima.

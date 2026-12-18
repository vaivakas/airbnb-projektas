# Airbnb kainos ir sezonai penkiuose Europos miestuose

Autorė: Vaiva. Kurso „biod2026“ duomenų analizės projektas.

## Klausimas

Kuo skiriasi Airbnb kainos ir sezonai Rygoje, Lisabonoje, Atėnuose, Vienoje ir Barselonoje?
Tai įdomu keliautojui (kur ir kada nakvynė pigesnė) ir miestui (kaip stipriai nuoma priklauso nuo sezono).

## Rezultatai

![Kainų pasiskirstymas penkiuose miestuose](figures/1_kainos.png)

Barselonoje įprasta naktis kainuoja 252 €, Rygoje – 71 €. „Įprasta“ reiškia vidurinę kainą (medianą): pusė skelbimų pigesni, pusė brangesni.

![Atsiliepimų sezoniškumas](figures/2_sezonai_skaidrei.png)

Atėnuose skirtumas tarp judriausio ir ramiausio mėnesio didžiausias, Barselonoje mažiausias. Rygos pikas – rugpjūtis, o Vienoje daugiausia atsiliepimų gruodį. Šio paveikslo [versija straipsniui (PDF)](figures/2_sezonai_straipsniui.pdf).

![Brangiausi kiekvieno miesto rajonai](figures/3_rajonai.png)

Visi trys brangiausi Barselonos rajonai kainuoja daugiau nei 300 €. Rygos brangiausiame rajone, senamiestyje (Vecpilsēta), įprasta naktis kainuoja 80 €.

![Skelbimų vietos miestuose](figures/4_zemelapiai.png)

Rygoje skelbimai susispietę centre, Vienoje išsibarstę po visą miestą.

![Atsiliepimai 2016–2025 m.](figures/5_istorija.png)

2020 m., prasidėjus pandemijai, atsiliepimų sumažėjo visuose penkiuose miestuose: nuo 45 % Rygoje iki 71 % Barselonoje.

## Išvados

- Barselona brangiausia, Ryga pigiausia: įprasta nakties kaina skiriasi 3,5 karto.
- Sezoniškumas stipriausias Atėnuose (3,0 karto), silpniausias Barselonoje (1,4 karto).
- Rygoje 77 % skelbimų yra 2 km spinduliu nuo skelbimų vidurio taško, Vienoje – tik 26 %.
- Kainas reikia lyginti atsargiai: 36 % Barselonos kainų apskaičiuotos mėnesio viešnagei. Su jomis vidurinė kaina būtų 191 €, be jų – 252 €.

## Duomenys

Šaltinis: [Inside Airbnb](https://insideairbnb.com/get-the-data/), licencija [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

| Miestas | Duomenų data | Skelbimų | Atsiliepimų |
|---|---|---|---|
| Ryga | 2026-09-25 | 3 420 | 189 269 |
| Lisabona | 2026-09-19 | 25 020 | 1 950 076 |
| Atėnai | 2026-09-22 | 15 134 | 986 851 |
| Viena | 2026-09-17 | 12 982 | 650 325 |
| Barselona | 2026-09-17 | 15 236 | 1 127 248 |

Duomenų šioje repozitorijoje nėra, juos atsisiunčia kodas. Inside Airbnb senus rinkinius pašalina, todėl vėliau nuorodas `src/download.py` faile gali tekti atnaujinti.

## Kaip paleisti

Reikia [Git](https://git-scm.com) ir [Anaconda arba Miniconda](https://www.anaconda.com/download).

```
git clone https://github.com/Vaiva2005/airbnb-projektas.git
cd airbnb-projektas
conda env create -f environment.yml
conda activate airbnb-projektas
python src/run_all.py
```

Paskutinė komanda atsisiunčia apie 150 MB duomenų, juos sutvarko ir iš naujo nupiešia visus paveikslus. Naujas miestas pridedamas viena eilute `CITIES` sąraše (`src/download.py`); paveikslams dar reikia jo spalvos ir pavadinimo `src/figures.py` faile.

| Failas | Ką daro |
|---|---|
| `src/download.py` | atsisiunčia duomenis į `data/raw/` |
| `src/cleaning.py` | valymo funkcijos su pavyzdžiais |
| `src/prepare.py` | sukuria tvarkingas lenteles `data/processed/` |
| `notebooks/01_quality.ipynb` | duomenų kokybės ataskaita |
| `src/figures.py` | nupiešia paveikslus į `figures/` |
| `src/run_all.py` | paleidžia viską iš eilės |

## Duomenų problemos

- 10 171 skelbimas neturi kainos. Jie palikti, bet į kainų paveikslus neįtraukti.
- 13 skelbimų kainuoja daugiau nei 10 000 € už naktį. Jie pažymėti ir į kainų paveikslus neįtraukti.
- 7 890 skelbimų kaina apskaičiuota 28 naktų ar ilgesnei viešnagei. Lyginant kainas jie neįtraukti.
- 3 020 skelbimų (Ryga ir Viena) rajonų pavadinimai buvo sugadinti dėl neteisingos koduotės. Jie atstatyti.
- Prie kainų parašytas `$`, bet iš tikrųjų tai eurai.

Nė viena eilutė neištrinta. Visi skaičiai ir sprendimų priežastys: [kokybės ataskaita](notebooks/01_quality.ipynb).

## Apribojimai

- Atsiliepimai nėra apsistojimai: ne kiekvienas svečias palieka atsiliepimą.
- Skelbimo kaina nėra sumokėta kaina: tai kaina, kurią skelbimas rodė duomenų rinkimo dieną, o ne tikras užsakymas.
- Matomi tik duomenų rinkimo dieną veikę skelbimai. Pašalintų skelbimų atsiliepimų nėra, todėl augimas po 2020 m. atrodo didesnis, nei buvo.
- Airbnb šiek tiek pastumia skelbimų koordinates, todėl vietos apytikslės.
- Lisabonos rinkinys apima ir aplinkines vietoves (pvz., Kaskaišą), ne tik patį miestą.

## DI naudojimas

Projektas darytas su kodavimo agentu Claude (Anthropic). Claude parašė kodą, kokybės ataskaitą, paveikslus ir šio README tekstą.

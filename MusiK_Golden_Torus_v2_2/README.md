# MusiK – Golden Torus v2.2: Spectrum Teeth

Päivitys nykyiseen Golden Torus -visualisaatioon. **Vain Golden Toruksen tiedostot korvataan.** Muut visualisaatiot säilyvät.

## Mitä muuttui

- Ulompi rengas piirtää nyt **144 tiheää, terävää spektripiikkiä**, ei v2.1:n pehmeää aaltopullistumaa.
- Jokaisen piikin tyvellä on lyhyt sileä väli, ja piikit kasvavat **vain uloimmalle puolelle**. Kromiheijastukset seuraavat muotoaan.
- Piikin maksimipituus on **0,78 maailmanyksikköä** (v2.1: 0,44). Kamera on siirretty hieman kauemmaksi, jotta piikit mahtuvat kuvaan.
- 48 todellista FFT-kaistaa näytetään kolmena vierekkäisenä piikkinä kaistaa kohti (väliarvoja interpoloidaan). **144 piikkiä eivät ole 144 erillistä taajuusmittausta.**
- 1D-signaali tallennetaan **4608 × 1 R32F -tekstuuriksi**, näytteenotto saumattomasti GL_REPEAT-säädöllä.
- Sisempi torus, vaalea kromikulta, Phong-peiliheijastukset, punavalkoinen ruudukkolattia ja 25 % nopeutettu pyörintä pysyvät v2.1:n mukaisina.
- Golden Torus vastaanottaa oikean MusiKin `analysis.spectrum`-signaalin, ei oskilloskooppidataa.

## Asennus

Sulje MusiK. Pura ZIP MusiK-repon juurihakemistoon ja aja:

```bash
unzip MusiK_Golden_Torus_v2_2.zip
python MusiK_Golden_Torus_v2_2/install_golden_torus_v2_2.py --repo .
uv run musik.py
```

Valitse Settings → Visualization → **Golden Torus**. Päivitysasennus on uudelleenajettava. Kaikki korvatut tiedostot varmuuskopioidaan muotoon `*.before_v2_2.bak`.

## Diagnostiikka visualisaatioikkunassa

- **T** – kytkee testispektrin päälle/pois. Testispektrissä piikkien on liikuttava selvästi, vaikka musiikkia ei soitettaisi. Oletuksena pois.
- **D** – näyttää kerran sekunnissa päätteen kautta FFT:n raakahuipun, muokatun huipun ja aktiivisten kaistojen määrän. Oletuksena pois.

Jos **T toimii mutta oikea musiikki ei**, ongelma on mitä todennäköisimmin äänen analyysin tai signaalikytkennän puolella. Avaa MusiK terminaalista, paina D ja tarkista ilmestyykö `[Golden Torus] FFT ...` -rivejä. Jos FFT-arvot pysyvät nollassa, tarkista MusiKin äänen analyysi; jos rivejä ei tule, tarkista `musik/app.py`-tiedoston `analysis.spectrum.connect(...)`.

## Hienosäätö

`musik/golden_torus.py`:

```python
OUTER_DISPLACE = 0.78  # maksimipiikin pituus
OUTER_TUBE_RADIUS = 0.11
```

`musik/golden_torus_spectrum.py`:

```python
TEETH_PER_BAND = 3    # 48 * 3 = 144 näkyvää piikkiä
```

**Huom:** `TEETH_PER_BAND` muuttaminen edellyttää lisäksi mesh-/profiiliresoluution sovittamista, joten älä muuta sitä ilman vastaavia muutoksia.

## Testaus

```bash
python -m unittest discover -s MusiK_Golden_Torus_v2_2/tests -v
```

Testattu v2.2:n spektriprofiilin terävyys, hiljaisuus, sauma sekä vaihteleva FFT-kaistamäärä. GLSL 330 vertex- ja fragment-shader kääntyivät ja linkittyivät Mesa/EGL OpenGL 4.5 -testikontekstissa. **MusiKin todellista Qt-äänitoistoa ei ole testattu tässä ympäristössä.**

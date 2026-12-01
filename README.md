# mi-weather

Laika ziņu aplikācija ar [Streamlit](https://streamlit.io), kas parāda pašreizējos laika apstākļus un prognozi lietotāja izvēlētai pilsētai.

Dati: [Open-Meteo](https://open-meteo.com) (bezmaksas, API atslēga nav vajadzīga).

## Palaišana

```bash
pip install -r requirements.txt
streamlit run weather_streamlit.py
```

Aplikācija atvērsies pārlūkā adresē http://localhost:8501.

## Iespējas

- Pilsētas meklēšana (ja ir vairākas vietas ar vienādu nosaukumu, var izvēlēties vajadzīgo)
- Pašreizējie laika apstākļi: temperatūra, mitrums, vējš, spiediens, nokrišņi, mākoņainība, saullēkts un saulriets
- Prognoze 1–14 dienām
- Temperatūras un nokrišņu grafiki, kopsavilkuma tabula

# PWS: Bewoonbaarheid van exoplaneten
# Start met: streamlit run pws_simulatie_gecorrigeerd.py
import math
import streamlit as st

# Natuurkundige constanten
SIGMA = 5.670374419e-8
G = 6.67430e-11
KB = 1.380649e-23
AMU = 1.66053906660e-27
AARDMASSA = 5.9722e24
AARDSTRAAL = 6.371e6
ZONNEFLUX = 1361

# Voorbeeldinstellingen: lichtkracht, afstand, albedo, massa, straal,
# druk, optische dikte en gemiddelde molecuulmassa.
# Tau is GEEN gemeten waarde: dit zijn illustratieve modelinstellingen.
# Voor de aarde is tau = 1,52 zo gekozen dat de berekende temperatuur
# ongeveer 15 graden Celsius is. Dat is een kalibratie, geen bewijs.
PLANETEN = {
    'Eigen planeet': (1., 1., .30, 1., 1., 1.013, 1.52, 29.),
    'Aarde': (1., 1., .30, 1., 1., 1.013, 1.52, 29.),
    'Venus': (1., .723, .77, .815, .950, 92., 130., 44.),
    'Mars': (1., 1.524, .25, .107, .532, .006, .05, 44.),
}


def bereken(lichtkracht, afstand, albedo, massa, straal, druk, tau, molecuulmassa):
    # Sterflux: straling wordt zwakker als de afstand groter wordt.
    sterflux = ZONNEFLUX * lichtkracht / afstand**2
    # Evenwichtstemperatuur: zonder broeikaseffect.
    teq = (sterflux * (1 - albedo) / (4 * SIGMA))**.25
    # Grijs atmosfeermodel uit het theoretisch kader (Eddington).
    # Bij geen atmosfeer of tau = 0 nemen we Ts = Teq.
    if druk == 0 or tau == 0:
        ts = teq
    else:
        ts = teq * (0.75 * (tau + 2 / 3))**.25
    # Zwaartekracht en ontsnappingssnelheid.
    m = massa * AARDMASSA
    r = straal * AARDSTRAAL
    g = G * m / r**2
    v = math.sqrt(2 * G * m / r) / 1000
    # Schaalhoogte bij een constante atmosferische temperatuur.
    h = KB * ts / (molecuulmassa * AMU * g) / 1000
    return sterflux, teq, ts, g, v, h


def watercontrole(temperatuur_k, druk_bar):
    # Alleen een grove indicatie. Bij andere drukken verandert het kookpunt.
    c = temperatuur_k - 273.15
    if c < 0:
        return 'Gemiddeld te koud volgens deze eenvoudige test.'
    if druk_bar < 1:
        return 'Druk lager dan 1 bar: geen betrouwbare uitspraak met deze test.'
    if c <= 100:
        return 'Vloeibaar water zou mogelijk kunnen zijn (niet aangetoond).'
    return 'Boven 100 graden: geen betrouwbare uitspraak met deze test.'


st.set_page_config(page_title='PWS Exoplaneten', page_icon='🪐', layout='wide')
# Lichte resultaatvakken en donkere, leesbare cijfers.
st.markdown('''<style>
.block-container {max-width:1150px; padding-top:2rem;}
div[data-testid="stMetric"] {background:#eaf4ff; border:1px solid #b7d5f5;
 border-radius:12px; padding:15px;}
div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"],
div[data-testid="stMetric"] [data-testid="stMetricValue"] * {color:#102b46 !important;}
</style>''', unsafe_allow_html=True)
st.title('Bewoonbaarheid van exoplaneten')
st.write('Verander de eigenschappen van een planeet en bekijk wat er gebeurt.')
st.caption('Dit is een vereenvoudigd model. De uitkomsten zijn geen metingen.')

with st.sidebar:
    st.header('Instellingen')
    keuze = st.selectbox('Voorbeeldplaneet', list(PLANETEN))
    voorbeeld = PLANETEN[keuze]
    st.subheader('Ster')
    l = st.number_input('Lichtkracht (zon = 1)', min_value=.01, value=voorbeeld[0], key=keuze+'l')
    a = st.number_input('Afstand (AE)', min_value=.05, value=voorbeeld[1], key=keuze+'a')
    st.subheader('Planeet')
    alb = st.slider('Bond-albedo', 0., 1., voorbeeld[2], .01, key=keuze+'alb')
    m = st.number_input('Massa (aardmassa)', min_value=.01, value=voorbeeld[3], key=keuze+'m')
    r = st.number_input('Straal (aardstraal)', min_value=.1, value=voorbeeld[4], key=keuze+'r')
    st.subheader('Atmosfeer')
    p = st.number_input('Druk (bar)', min_value=0., value=voorbeeld[5], format='%.3f', key=keuze+'p')
    tau = st.number_input('Optische dikte (tau)', min_value=0., value=voorbeeld[6], key=keuze+'tau')
    mu = st.number_input('Molecuulmassa (u)', min_value=1., value=voorbeeld[7], key=keuze+'mu')
    st.caption('Tau is een gekozen modelwaarde. Voor de aarde is 1,52 afgestemd op ongeveer 15 °C.')

s, teq, ts, g, v, h = bereken(l, a, alb, m, r, p, tau, mu)
tab1, tab2 = st.tabs(['Resultaten', 'Onderzoek met grafieken'])
with tab1:
    st.subheader('Berekende eigenschappen')
    k1, k2, k3 = st.columns(3)
    k1.metric('Sterflux', f'{s:.1f} W/m²')
    k2.metric('Evenwichtstemperatuur', f'{teq:.1f} K')
    k3.metric('Model-oppervlaktetemperatuur', f'{ts-273.15:.1f} °C')
    k4, k5, k6 = st.columns(3)
    k4.metric('Zwaartekracht', f'{g:.2f} m/s²')
    k5.metric('Ontsnappingssnelheid', f'{v:.2f} km/s')
    k6.metric('Schaalhoogte', f'{h:.1f} km')
    st.info(watercontrole(ts, p))
    if keuze == 'Aarde':
        st.caption('De temperatuur van de aarde is met de gekozen tau afgestemd op circa 15 °C. Dit is geen onafhankelijke voorspelling.')
with tab2:
    onderwerp = st.selectbox('Kies een onderzoek', ['Afstand tot de ster', 'Optische dikte', 'Planeetmassa'])
    grafiek = []
    for i in range(101):
        aa, tt, mm = a, tau, m
        if onderwerp == 'Afstand tot de ster':
            x = .2 + i * 2.8 / 100
            aa = x
            xnaam, ynaam = 'Afstand (AE)', 'Temperatuur (°C)'
        elif onderwerp == 'Optische dikte':
            x = i * 20 / 100
            tt = x
            xnaam, ynaam = 'Optische dikte', 'Temperatuur (°C)'
        else:
            x = .1 + i * 9.9 / 100
            mm = x
            xnaam, ynaam = 'Massa (aardmassa)', 'Ontsnappingssnelheid (km/s)'
        ss, eq, temp, gg, esc, hh = bereken(l, aa, alb, mm, r, p, tt, mu)
        y = esc if onderwerp == 'Planeetmassa' else temp - 273.15
        grafiek.append({xnaam: x, ynaam: y})
    st.line_chart(grafiek, x=xnaam, y=ynaam)
    st.caption('Bij de grafiek verandert één invoerwaarde; de overige blijven gelijk.')

st.caption('Beperking: het Eddington-model kan bij heel kleine positieve tau een onrealistische sprong geven. De echte temperatuur hangt ook af van wolken, circulatie en samenstelling van de atmosfeer.')

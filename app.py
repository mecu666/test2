import streamlit as st
import pandas as pd
import requests
from geopy.geocoders import Nominatim

# 1. Konfiguracja wyglądu strony www (WYMUSZONY PEŁNY EKRAN)
st.set_page_config(page_title="NomadBudget", page_icon="🌍", layout="wide")

# Nagłówki główne
st.title("🌍 NomadBudget")
st.subheader("Optymalizacja relokacji na podstawie kosztów życia")
st.write("Wprowadź swój budżet w panelu bocznym i przełączaj zakładki, aby zobaczyć pełną analizę.")

# 2. Trik w CSS do powiększenia czcionek w st.metric i obsługa dynamicznych kolorów alertu
st.markdown("""
    <style>
    [data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
        font-weight: bold;
    }
    [data-testid="stMetricLabel"] {
        font-size: 1.1rem !important;
    }
    /* Dynamiczne klasy dla Alertu Budżetowego */
    .alert-zielony { color: #2ecc71 !important; font-size: 2.5rem !important; font-weight: bold; }
    .alert-pomaranczowy { color: #e67e22 !important; font-size: 2.5rem !important; font-weight: bold; }
    .alert-czerwony { color: #e74c3c !important; font-size: 2.5rem !important; font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)

# 3. Słownik do automatycznego dodawania flag (Emoji)
SLOWNIK_FLAG = {
    'India': '🇮🇳', 'Pakistan': '🇵🇰', 'Egypt': '🇪🇬', 'Iran': '🇮🇷', 'Nepal': '🇳🇵',
    'Germany': '🇩🇪', 'Poland': '🇵🇱', 'Switzerland': '🇨🇭', 'United Arab Emirates': '🇦🇪',
    'United States': '🇺🇸', 'United Kingdom': '🇬🇧', 'Thailand': '🇹🇭', 'Indonesia': '🇮🇩',
    'Czech Republic': '🇨🇿', 'Hungary': '🇭🇺', 'Bulgaria': '🇧🇬', 'France': '🇫🇷', 'Spain': '🇪🇸'
}

def pobierz_flage(nazwa_kraju):
    return SLOWNIK_FLAG.get(nazwa_kraju, '🏳️')

# 4. Inteligentne mapowanie krajów do ich walut
SLOWNIK_WALUT_KRAJOW = {
    'Germany': 'EUR', 'United Arab Emirates': 'USD', 'Switzerland': 'CHF', 
    'India': 'INR', 'Egypt': 'EUR', 'Nepal': 'INR', 'Pakistan': 'INR', 
    'Iran': 'INR', 'Poland': 'PLN', 'United Kingdom': 'GBP', 'United States': 'USD',
    'Thailand': 'THB', 'Indonesia': 'IDR', 'Czech Republic': 'CZK', 'Hungary': 'HUF', 'Bulgaria': 'BGN'
}

# 5. Wczytywanie danych z pliku CSV
@st.cache_data
def wczytaj_dane():
    df = pd.read_csv('projekt programowanie - Arkusz1.csv', sep=',', header=1)
    if 'Unnamed: 0' in df.columns:
        df = df.drop(columns=['Unnamed: 0'])
    df.columns = df.columns.str.strip()
    return df

df = wczytaj_dane()

# 6. Pobieranie kursów walut na żywo przez API z obsługą błędów (Fallback)
@st.cache_data(ttl=3600)
def pobierz_kursy_live():
    sztywne_kursy = {
        'PLN': 1.0, 'EUR': 4.32, 'USD': 4.05, 'CHF': 4.55, 'GBP': 5.10,
        'INR': 0.048, 'THB': 0.11, 'IDR': 0.00026, 'CZK': 0.17, 'HUF': 0.011, 'BGN': 2.21
    }
    try:
        url = "https://open.er-api.com/v6/latest/USD"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            dane = response.json()
            rates = dane.get('rates', {})
            if 'PLN' in rates:
                usd_to_pln = rates['PLN']
                kursy_live = {waluta: usd_to_pln / rates[waluta] for waluta in sztywne_kursy.keys() if waluta in rates}
                kursy_live['PLN'] = 1.0
                return kursy_live
    except Exception:
        pass
    return sztywne_kursy

kursy_aktualne = pobierz_kursy_live()

# --- PANEL BOCZNY ---
st.sidebar.header("⚙️ Parametry wejściowe")
budzet_pln = st.sidebar.slider("Twój budżet w PLN:", min_value=1000, max_value=50000, value=5000, step=500)

st.sidebar.subheader("🎒 Styl życia")
styl_zycia = st.sidebar.radio(
    "Wybierz poziom wydatków:",
    ["Oszczędny (Backpacker)", "Standardowy (Normal Nomad)", "Luksusowy (High-Life)"]
)

if styl_zycia == "Oszczędny (Backpacker)":
    mnoznik_bazy = 150
elif styl_zycia == "Standardowy (Normal Nomad)":
    mnoznik_bazy = 250
else:
    mnoznik_bazy = 500

lista_miast = sorted(df['City'].unique())
miasto_docelowe = st.sidebar.selectbox("Wybierz miasto docelowe:", lista_miast)

kraj_docelowy = miasto_docelowe.split(',')[-1].strip() if ',' in str(miasto_docelowe) else str(miasto_docelowe)
domyslna_waluta = SLOWNIK_WALUT_KRAJOW.get(kraj_docelowy, 'EUR')

lista_walut = list(kursy_aktualne.keys())

try:
    indeks_waluty = lista_walut.index(domyslna_waluta)
except ValueError:
    indeks_waluty = 0

waluta_lokalna = st.sidebar.selectbox("Waluta lokalna w tym kraju:", lista_walut, index=indeks_waluty)

# --- LOGIKA I OBLICZENIA ---
dane_cel = df[df['City'] == miasto_docelowe]
dane_waw = df[df['City'] == 'Warsaw, Poland']

if not dane_cel.empty and not dane_waw.empty:
    idx_cel = dane_cel['Cost of Living Index'].values[0]
    idx_waw = dane_waw['Cost of Living Index'].values[0]
    
    kurs = kursy_aktualne.get(waluta_lokalna, 1.0)
    kwota_lokalna = budzet_pln / kurs
    sila_nabywcza_pln = (budzet_pln * idx_waw) / idx_cel
    
    koszt_dzienny_pln = (idx_cel / 100) * mnoznik_bazy
    # NAPRAWIONA LINIA: Czyste i poprawne przeliczenie kosztu bez zbędnych słów kluczowych
    koszt_dzienny_lokalny = koszt_dzienny_pln / kurs
    
    liczba_dni = budzet_pln / koszt_dzienny_pln

    # --- TWORZENIE ZAKŁADEK ---
    tab1, tab2, tab3 = st.tabs(["🔢 Kalkulator Główny", "📊 Wykresy i Mapa", "💡 Rekomendacje Kierunków"])

    # --- ZAKŁADKA 1: KALKULATOR GŁÓWNY ---
    with tab1:
        st.write(f"### Podsumowanie finansowe — tryb: *{styl_zycia}*")
        
        if liczba_dni >= 90:
            klasa_koloru = "alert-zielony"
            status_text = f"🚀 Genialny kierunek! Przetrwasz tam ponad 3 miesiące ({int(liczba_dni)} dni) przy tym standardzie."
        elif liczba_dni >= 30:
            klasa_koloru = "alert-pomaranczowy"
            status_text = f"✅ Dobry wybór. Przetrwasz tam pełny miesiąc ({int(liczba_dni)} dni)."
        else:
            klasa_koloru = "alert-czerwony"
            status_text = f"⚠️ Budżet na styk. Starczy Ci jedynie na {int(liczba_dni)} dni. Rozważ zmianę stylu życia na tańszy."

        kol1, kol2, kol3 = st.columns(3)
        with kol1:
            st.metric(label="Gotówka na miejscu", value=f"{kwota_lokalna:.2f} {waluta_lokalna}")
        with kol2:
            st.metric(
                label="Szacowany koszt dzienny", 
                value=f"{koszt_dzienny_pln:.2f} zł", 
                delta=f"{koszt_dzienny_lokalny:.2f} {waluta_lokalna} / dzień",
                delta_color="off"
            )
        with kol3:
            st.write("<span style='font-size: 1.1rem; color: #cbd5e1;'>Czas przetrwania</span>", unsafe_allow_html=True)
            st.markdown(f"<p class='{klasa_koloru}'>{int(liczba_dni)} dni</p>", unsafe_allow_html=True)

        st.write("---")
        st.subheader("Analiza potencjału relokacji")
        st.info(f"Twoje **{budzet_pln} PLN** w mieście **{miasto_docelowe}** kupi tyle samo produktów i usług, co **{sila_nabywcza_pln:.2f} PLN** w Warszawie!")

        if liczba_dni >= 90:
            st.success(status_text)
        elif liczba_dni >= 30:
            st.success(status_text)
        else:
            st.warning(status_text)

        st.write("---")
        st.subheader("📥 Generuj podsumowanie")
        
        tekst_raportu = f"""========================================
RAPORT NOMADBUDGET DLA: {miasto_docelowe}
========================================
- Wprowadzony budzet początkowy: {budzet_pln} PLN
- Wybrany styl zycia: {styl_zycia}
- Gotowka w lokalnej walucie: {kwota_lokalna:.2f} {waluta_lokalna}
- Szacowany koszt dzienny: {koszt_dzienny_pln:.2f} PLN ({koszt_dzienny_lokalny:.2f} {waluta_lokalna})
- Maksymalny czas przetrwania: {int(liczba_dni)} dni

Wnioski:
{status_text}

Generowano automatycznie przez aplikację NomadBudget.
========================================"""

        st.download_button(
            label="💾 Pobierz raport tekstowy (.txt)",
            data=tekst_raportu,
            file_name=f"Raport_NomadBudget_{miasto_docelowe.replace(', ', '_')}.txt",
            mime="text/plain"
        )

    # --- ZAKŁADKA 2: WYKRESY I MAPA ---
    with tab2:
        kol_wykres, kol_mapa = st.columns(2)
        
        with kol_wykres:
            st.subheader("📉 Indeks Kosztów Życia")
            dane_wykresu = df[df['City'].isin(['Warsaw, Poland', miasto_docelowe])][['City', 'Cost of Living Index']].set_index('City')
            st.bar_chart(dane_wykresu, width="stretch")
            
        with kol_mapa:
            st.subheader("📍 Pozycja Geograficzna")
            try:
                geolocator = Nominatim(user_agent="nomad_budget_app")
                location = geolocator.geocode(miasto_docelowe)
                if location:
                    map_data = pd.DataFrame({'lat': [location.latitude], 'lon': [location.longitude]})
                    st.map(map_data, zoom=9)
                else:
                    st.warning("Nie udało się znaleźć współrzędnych GPS.")
            except Exception:
                map_data = pd.DataFrame({'lat': [52.2297], 'lon': [21.0122]})
                st.map(map_data)

    # --- ZAKŁADKA 3: REKOMENDACJE (TOP 10 NAJTAŃSZYCH I TOP 10 NAJDROŻSZYCH) ---
    with tab3:
        st.subheader("💡 Kompleksowe zestawienie kierunków")
        st.write(f"Analiza alternatywnych miast świata przy budżecie **{budzet_pln} PLN** w trybie *{styl_zycia}*:")

        df_analiza = df.copy()
        df_analiza['Koszt Dzienny (PLN)'] = (df_analiza['Cost of Living Index'] / 100) * mnoznik_bazy
        df_analiza['Dni Przetrwania_Raw'] = (budzet_pln / df_analiza['Koszt Dzienny (PLN)']).astype(int)
        
        df_analiza['Kraj'] = df_analiza['City'].apply(lambda x: x.split(',')[-1].strip() if ',' in str(x) else str(x))
        df_analiza['Kraj'] = df_analiza['Kraj'].apply(lambda x: x.split(' ')[-1].strip() if ' ' in str(x) and len(x.split(' ')[0]) <= 2 else x)
        df_analiza['Flaga'] = df_analiza['Kraj'].apply(pobierz_flage)
        df_analiza['Kraj'] = df_analiza['Flaga'] + " " + df_analiza['Kraj']

        df_analiza['Szacowany Koszt Dzienny'] = df_analiza['Koszt Dzienny (PLN)'].apply(lambda x: f"{x:.2f} zł")
        df_analiza['Dni Przetrwania'] = df_analiza['Dni Przetrwania_Raw'].apply(lambda x: f"{x} dni")

        df_unikalne = df_analiza.drop_duplicates(subset=['Flaga'], keep='first')

        # Wyciągnięcie TOP 10 Najtańszych
        df_najtansze = df_unikalne.sort_values(by='Cost of Living Index', ascending=True).head(10)
        top10_najtansze = df_najtansze[['City', 'Kraj', 'Cost of Living Index', 'Szacowany Koszt Dzienny', 'Dni Przetrwania']]
        top10_najtansze = top10_najtansze.rename(columns={'City': 'Miasto', 'Cost of Living Index': 'Indeks Kosztów'})

        # Wyciągnięcie TOP 10 Najdroższych
        df_najdrozsze = df_unikalne.sort_values(by='Cost of Living Index', ascending=False).head(10)
        top10_najdrozsze = df_najdrozsze[['City', 'Kraj', 'Cost of Living Index', 'Szacowany Koszt Dzienny', 'Dni Przetrwania']]
        top10_najdrozsze = top10_najdrozsze.rename(columns={'City': 'Miasto', 'Cost of Living Index': 'Indeks Kosztów'})

        # Wyświetlenie tabel obok siebie
        kol_lewa, kol_prawa = st.columns(2)

        with kol_lewa:
            st.success("🟢 TOP 10 Najtańszych Kierunków (Zaszalejesz najdłużej)")
            st.dataframe(top10_najtansze.set_index('Miasto'), width="stretch")

        with kol_prawa:
            st.error("🔴 TOP 10 Najdroższych Kierunków (Budżet ucieka najszybciej)")
            st.dataframe(top10_najdrozsze.set_index('Miasto'), width="stretch")

else:
    st.error("Błąd ładowania danych dla wybranego miasta.")
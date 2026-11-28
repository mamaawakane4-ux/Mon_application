import streamlit as st
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
from requests import get
from bs4 import BeautifulSoup as bs

#  TITRE ET DESCRIPTION 
st.markdown("<h1 style='text-align: center; color: black;'>MY BEST DATA APP</h1>", unsafe_allow_html=True)

st.markdown("""
This app performs webscraping of data from books.toscrape, dakar-auto (motos), gaaraas (voitures) and climatological bulletins 2020-2021 (weather stations) over multiples pages. And we can also download scraped data from the app directly without scraping them.
* **Python libraries:** base64, pandas, streamlit, requests, bs4, sqlite3
* **Data source:** [Books-ToScrape](https://books.toscrape.com/) -- [Dakar-Auto](https://dakar-auto.com/) -- [Gaaraas](https://www.gaaraas.com/) -- Bulletins climatologiques 2020-2021 (PDF).
""")


#  FONCTIONS 
# Fonction de loading des données (comme celle du prof)
def load_(dataframe, title, key):
    st.markdown("""
    <style>
    div.stButton {text-align:center}
    </style>""", unsafe_allow_html=True)

    if st.button(title, key):
        st.subheader('Display data dimension')
        st.write('Data dimension: ' + str(dataframe.shape[0]) + ' rows and ' + str(dataframe.shape[1]) + ' columns.')
        st.dataframe(dataframe)


# Lire une table de la base de données SQL
def lire_table(nom_table):
    conn = sqlite3.connect('data/ma_base.db')
    df = pd.read_sql('SELECT * FROM ' + nom_table, conn)
    conn.close()
    return df


# Scraper les livres avec BeautifulSoup sur plusieurs pages
def scrape_livres(nb_pages):
    data = []
    for index_page in range(1, nb_pages + 1):
        url = f'https://books.toscrape.com/catalogue/page-{index_page}.html'
        page_source = get(url)
        soup_page = bs(page_source.content, 'html.parser')
        containers = soup_page.find_all('li', 'col-xs-6 col-sm-4 col-md-3 col-lg-3')

        for container in containers:
            url_container = 'https://books.toscrape.com/catalogue/' + container.find('a')['href']
            container_src = get(url_container)
            soup_container = bs(container_src.content, 'html.parser')
            try:
                titre = soup_container.find('h1').text
                prix = soup_container.find('p', 'price_color').text.strip('£')
                gen_info = soup_container.find('p', 'instock availability').text.strip().split()
                instock = ' '.join(gen_info[:2])
                number_product = gen_info[2].strip('(')
                ligne = soup_container.find('table', class_='table table-striped').find_all('tr')
                prix_sans_taxe = ligne[2].find('td').text.strip('£')
                prix_avec_taxe = ligne[3].find('td').text.strip('£')
                upc = ligne[0].find('td').text
                dic = {
                    'titre': titre,
                    'prix': prix,
                    'instock': instock,
                    'number_product': number_product,
                    'prix_sans_taxe': prix_sans_taxe,
                    'prix_avec_taxe': prix_avec_taxe,
                    'upc': upc
                }
                data.append(dic)
            except:
                pass
    return pd.DataFrame(data)


# Scraper les motos (dakar-auto) avec BeautifulSoup sur plusieurs pages
def scrape_motos(nb_pages):
    data = []
    for i in range(1, nb_pages + 1):
        url = f'https://dakar-auto.com/senegal/motos-and-scooters-3?&page={i}'
        page_source = get(url)
        soup_page = bs(page_source.content, 'html.parser')
        containers = soup_page.find_all('div', 'listing-card')

        for container in containers:
            url_container = 'https://dakar-auto.com' + container.find('a')['href']
            page_cont = get(url_container)
            soup_page_cont = bs(page_cont.content, 'html.parser')
            try:
                ref_ = soup_page_cont.find('span', class_='listing-item__details__ad-id').text.strip()
                ann_kil = soup_page_cont.find_all('li', class_='listing-item__attribute')
                dic = {
                    'titre': container.find('h2').text.strip(),
                    'ref_numero': ref_.replace('Ref.:', '').strip(),
                    'kilometrage': ann_kil[0].text.strip(),
                    'annee': ann_kil[1].text.strip(),
                    'prix': soup_page_cont.find('h4').text.strip(),
                    'mess': soup_page_cont.find('div', 'listing-item__description').text.strip(),
                    'adresse': soup_page_cont.find('span', class_='listing-item__address-location').text.strip()
                }
                data.append(dic)
            except:
                pass
    return pd.DataFrame(data)


# Scraper les voitures (gaaraas) avec BeautifulSoup sur plusieurs pages
def scrape_voitures(nb_pages):
    data = []
    for index_page in range(1, nb_pages + 1):
        url = f"https://www.gaaraas.com/fr/users/dakar-auto?page={index_page}"
        page = get(url)
        soup_page = bs(page.content, "html.parser")
        containers = soup_page.find_all('a', class_='common-ad-card')

        for container in containers:
            try:
                url_container = 'https://www.gaaraas.com' + container['href']
                page_container = get(url_container)
                soup_container = bs(page_container.content, 'html.parser')
                props = soup_container.find_all('div', class_='prop')
                dic = {
                    'url_container': url_container,
                    'moteur': props[0].find_all('span')[-1].text.strip(),
                    'boite': props[1].find_all('span')[-1].text.strip(),
                    'kilometrage': props[2].find_all('span')[-1].text.replace('km', '').replace('Km', '').replace(' ', '').strip(),
                    'annee': props[3].find_all('span')[-1].text.strip(),
                    'couleur': props[4].find_all('span')[-1].text.strip(),
                    'carrosserie': props[5].find_all('span')[-1].text.strip(),
                    'carburant': props[6].find_all('span')[-1].text.strip(),
                    'clim': props[7].find_all('span')[-1].text.strip(),
                    'volant': props[8].find_all('span')[-1].text.strip(),
                    'condition': props[9].find_all('span')[-1].text.strip(),
                    'mess': soup_container.find('div', class_='comment-wrapper').find('p').text.strip()
                }
                data.append(dic)
            except:
                pass
    return pd.DataFrame(data)


# Afficher un tableau avec sa dimension (comme chez le prof)
def afficher(dataframe):
    st.subheader('Display data dimension')
    st.write('Data dimension: ' + str(dataframe.shape[0]) + ' rows and ' + str(dataframe.shape[1]) + ' columns.')
    st.dataframe(dataframe)


#  STYLE DES BOUTONS 
st.markdown('''<style> .stButton>button {
    font-size: 12px;
    height: 3em;
    width: 25em;
}</style>''', unsafe_allow_html=True)


#  BARRE LATÉRALE 
st.sidebar.header('User Input Features')
Pages = st.sidebar.selectbox('Pages indexes', list(range(1, 11)))
Choices = st.sidebar.selectbox('Options', ['Scrape data using beautifulSoup', 'Download scraped data', 'Dashbord of the data', 'Evaluate the App'])


#  OPTION 1 : SCRAPER AVEC BEAUTIFULSOUP 
if Choices == 'Scrape data using beautifulSoup':
    st.write('Le scraping se fait en direct sur ' + str(Pages) + ' page(s). Cela peut prendre un peu de temps.')

    st.markdown("""
    <style>
    div.stButton {text-align:center}
    </style>""", unsafe_allow_html=True)

    if st.button('Vehicles data', key='1'):
        afficher(scrape_voitures(Pages))

    if st.button('Motocycle data', key='2'):
        afficher(scrape_motos(Pages))

    if st.button('Books data', key='3'):
        afficher(scrape_livres(Pages))


#  OPTION 2 : TÉLÉCHARGER LES DONNÉES BRUTES (WEB SCRAPER ET PDF) 
elif Choices == 'Download scraped data':
    # Données brutes issues du scraping no-code Web Scraper (non nettoyées)
    brut_motos = pd.read_excel('data/dakar-auto-com_brut.xlsx')
    brut_livres = pd.read_excel('data/books-toscrape-com_projet.xlsx')
    brut_voitures = pd.read_excel('data/gaaraas-com.xlsx')

    load_(brut_motos, 'Motocycle data', '2')
    with open('data/dakar-auto-com_brut.xlsx', 'rb') as fichier:
        st.download_button('Download Motocycle data (xlsx)', fichier.read(), file_name='dakar-auto-com_brut.xlsx')

    load_(brut_livres, 'Books data', '3')
    with open('data/books-toscrape-com_projet.xlsx', 'rb') as fichier:
        st.download_button('Download Books data (xlsx)', fichier.read(), file_name='books-toscrape-com_projet.xlsx')

    load_(brut_voitures, 'Vehicles data', '4')
    with open('data/gaaraas-com.xlsx', 'rb') as fichier:
        st.download_button('Download Vehicles data (xlsx)', fichier.read(), file_name='gaaraas-com.xlsx')

    # Données des bulletins climatologiques (extraites des PDF, lues dans la base SQL)
    bulletins = lire_table('bulletins')
    load_(bulletins, 'Bulletins data', '5')
    st.download_button('Download Bulletins data (csv)', bulletins.to_csv(index=False))


#  OPTION 3 : DASHBOARD DES DONNÉES NETTOYÉES 
elif Choices == 'Dashbord of the data':
    # Données nettoyées, lues depuis la base de données SQL
    motos = lire_table('motos')
    livres = lire_table('livres')
    voitures = lire_table('voitures')
    bulletins = lire_table('bulletins')

    st.markdown("""
    <style>
    div.stButton {text-align:center}
    </style>""", unsafe_allow_html=True)

    # ---------- Dashboard des motos (cliquer sur le bouton pour voir les graphiques) ----------
    if st.button('Motocycle dashboard', key='6'):
        col1, col2 = st.columns(2)

        # Graphique 1 : top 5 des marques de motos
        with col1:
            fig1, ax1 = plt.subplots()
            top_marques = motos['marque'].value_counts().head(5)
            sns.barplot(x=top_marques.index, y=top_marques.values, ax=ax1, color='darkseagreen')
            ax1.set_title('Top 5 des marques de motos')
            ax1.set_xlabel('marque')
            ax1.set_ylabel("nombre d'annonces")
            st.pyplot(fig1)

        # Graphique 2 : variation du prix des motos suivant les années
        with col2:
            fig2, ax2 = plt.subplots()
            sns.lineplot(data=motos, x='annee', y='prix', ax=ax2, color='darkseagreen')
            ax2.set_title('Variation du prix des motos suivant les années')
            st.pyplot(fig2)

    # ---------- Dashboard des livres ----------
    if st.button('Books dashboard', key='7'):
        col1, col2 = st.columns(2)

        # Graphique 3 : répartition des prix des livres
        with col1:
            fig3, ax3 = plt.subplots()
            sns.histplot(livres['prix'], ax=ax3, color='lightblue')
            ax3.set_title('Répartition des prix des livres (£)')
            ax3.set_xlabel('prix')
            st.pyplot(fig3)

        # Graphique 4 : top 5 des quantités en stock des livres
        with col2:
            fig4, ax4 = plt.subplots()
            top_stock = livres['number_product'].value_counts().head(5)
            sns.barplot(x=top_stock.index.astype(str), y=top_stock.values, ax=ax4, color='lightblue')
            ax4.set_title('Top 5 des quantités en stock des livres')
            ax4.set_xlabel('quantité en stock')
            ax4.set_ylabel('nombre de livres')
            st.pyplot(fig4)

    # ---------- Dashboard des voitures ----------
    if st.button('Vehicles dashboard', key='8'):
        col1, col2 = st.columns(2)

        # Graphique 5 : voitures selon le carburant
        with col1:
            fig5, ax5 = plt.subplots()
            carburant = voitures['carburant'].value_counts()
            sns.barplot(x=carburant.index, y=carburant.values, ax=ax5, color='tan')
            ax5.set_title('Voitures selon le carburant')
            ax5.set_xlabel('carburant')
            ax5.set_ylabel("nombre d'annonces")
            st.pyplot(fig5)

        # Graphique 6 : top 5 des carrosseries de voitures
        with col2:
            fig6, ax6 = plt.subplots()
            carrosserie = voitures['carrosserie'].value_counts().head(5)
            sns.barplot(x=carrosserie.index, y=carrosserie.values, ax=ax6, color='tan')
            ax6.set_title('Top 5 des carrosseries de voitures')
            ax6.set_xlabel('carrosserie')
            ax6.set_ylabel("nombre d'annonces")
            st.pyplot(fig6)

    #  Dashboard des bulletins climatologiques 
    if st.button('Bulletins dashboard', key='9'):
        col1, col2 = st.columns(2)

        # Graphique 7 : température maximale moyenne par mois
        with col1:
            fig7, ax7 = plt.subplots()
            ordre_mois = ['janvier', 'fevrier', 'mars', 'avril', 'mai', 'novembre', 'decembre']
            sns.barplot(data=bulletins, x='mois', y='tmax_maxmax', order=ordre_mois, ax=ax7, color='salmon')
            ax7.set_title('Température maximale moyenne par mois')
            ax7.set_xlabel('mois')
            ax7.set_ylabel('tmax_maxmax (°C)')
            plt.setp(ax7.get_xticklabels(), rotation=45)
            st.pyplot(fig7)

        # Graphique 8 : top 5 des stations les plus chaudes
        with col2:
            fig8, ax8 = plt.subplots()
            top_stations = bulletins.groupby('station')['tmax_maxmax'].mean().sort_values(ascending=False).head(5)
            sns.barplot(x=top_stations.index, y=top_stations.values, ax=ax8, color='salmon')
            ax8.set_title('Top 5 des stations les plus chaudes')
            ax8.set_xlabel('station')
            ax8.set_ylabel('tmax_maxmax moyenne (°C)')
            st.pyplot(fig8)


# OPTION 4 : FORMULAIRES D'ÉVALUATION 

else:
    st.markdown("<h2 style='text-align: center;'>Give your Feedback</h2>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        st.link_button('Kobo Evaluation Form', 'https://ee.kobotoolbox.org/x/JvUQjhzd')
    with col2:
        st.link_button('Google Forms Evaluation', 'https://forms.gle/HdfuW5TA5byuXTsm8')


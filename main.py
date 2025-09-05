from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from sqlalchemy.testing.config import Config
from tqdm import tqdm
from google import genai
import config
from sqlalchemy import create_engine
import pandas as pd

options = Options()
options.add_argument('--headless=new')
options.add_argument('--disable-gpu')
options.add_argument('--no-sandbox')
options.add_argument('--window-size=1920,1080')

print('Iniciando busca das noticias no site do G1 CE')
driver = webdriver.Chrome(options=options)
driver.get('https://g1.globo.com/ce/ceara/')
link_list = []

father_component = driver.find_element(By.CLASS_NAME, 'areatemplate-esquerda')
titles = father_component.find_elements(By.TAG_NAME, 'a')

print('Iniciando processamento das noticas')
for title in tqdm(titles):
    link = title.get_attribute('href')
    if title.text != '' and 'pagina' not in link.lower():
        values_dict = {'title': title.text, 'url': link, 'main_category': '', 'secondary_category': ''}
        link_list.append(values_dict)

driver.quit()

print('Enviando para o gemini categorizar')
news_prompt = ''
for index,  news_data in enumerate(link_list):
    title = news_data['title']
    news_prompt += f'{index + 1}-{title},'

client = genai.Client(api_key=config.genai_key)
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=f"Voce e um jornalista. Como categorizaria as seguintes noticias?Quero que gere uma lista e retorne no formato numero-categoria1,categoria2; sem nenhum texto adicional.{news_prompt}",
)

print('Salvando os dados')
splitted_response = response.text.replace('\n', '').split(';')

counter = 0
for news in splitted_response:
    split_news = news.split('-')
    if split_news != [''] and news != '':
        link_list[counter]['main_category'] = split_news[1].split(',')[0]
        link_list[counter]['secondary_category'] = split_news[1].split(',')[1]
    counter += 1

df_news = pd.DataFrame(link_list)

engine = create_engine(f"mysql+pymysql://{config.db_user}:{config.db_password}@{config.db_host}:{config.db_port}/{config.db_name}")
df_news.to_sql('news', engine, if_exists='replace', index=False)

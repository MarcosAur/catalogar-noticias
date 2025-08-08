from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.print_page_options import PrintOptions
from tqdm import tqdm
from google import genai
import config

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
        values_dict = {'title': title.text, 'url': link, 'categories': []}
        link_list.append(values_dict)

driver.quit()

# print(link_list)

print('Enviando para o gemini categorizar')
news_prompt = ''
news_number = 1
for news_data in link_list:
    title = news_data['title']
    news_prompt += f'{news_number}-{title},'
    news_number += 1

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
        link_list[counter]['categories'] = split_news[1].split(',')
    counter += 1

print(link_list)

# TODO: Criar o salvamento no banco de dados
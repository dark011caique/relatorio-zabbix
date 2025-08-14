from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException
from datetime import datetime, timedelta
import pandas as pd
import time
import subprocess
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Função para abrir o navegador conectado ao Chrome já aberto
def chrome():
    chrome_user_data_dir = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

    options = webdriver.ChromeOptions()
    options.add_experimental_option("debuggerAddress", "localhost:9222")
    options.add_argument(f"user-data-dir={chrome_user_data_dir}")

    try:
        driver = webdriver.Chrome(options=options)
        print("✅ Navegador conectado.")
    except Exception:
        print("❌ Falha ao conectar. Tentando abrir o Chrome em modo de depuração...")
        chrome_user_data_dir = r"C:\Users\Win10\AppData\Local\Google\Chrome\User Data"
        chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        chrome_command = f'"{chrome_path}" --remote-debugging-port=9222 --user-data-dir="C:\\ChromeDebug"'
        subprocess.Popen(chrome_command, shell=True)
        time.sleep(2)
        options = webdriver.ChromeOptions()
        options.add_experimental_option("debuggerAddress", "localhost:9222")
        options.add_argument(f"user-data-dir={chrome_user_data_dir}")
        driver = webdriver.Chrome(options=options)
    return driver

# Inicializa o driver
driver = chrome()

# Abre a página do Zabbix com o filtro de problemas
driver.get("http://radar.adiq.local/zabbix/zabbix.php?show=2&name=&severities%5B4%5D=4&severities%5B5%5D=5&inventory%5B0%5D%5Bfield%5D=type&inventory%5B0%5D%5Bvalue%5D=&evaltype=0&tags%5B0%5D%5Btag%5D=&tags%5B0%5D%5Boperator%5D=0&tags%5B0%5D%5Bvalue%5D=&show_tags=3&tag_name_format=0&tag_priority=&show_opdata=0&show_timeline=1&filter_name=&filter_show_counter=0&filter_custom_time=0&sort=clock&sortorder=DESC&age_state=0&show_suppressed=0&unacknowledged=0&compact_view=0&details=0&highlight_row=0&action=problem.view")

# Aguarda a página carregar completamente
time.sleep(5)

# Aguarda o campo ficar visível e interagível
campo1 = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable((By.XPATH, '//*[@id="from"]'))
)
# Clica e limpa com CTRL+A + BACKSPACE
try:
    campo1.click()
    campo1.send_keys(Keys.CONTROL + "a")
    campo1.send_keys(Keys.BACKSPACE)
    print("✅ campo1 'from' limpo com sucesso.")
except Exception as e:
    print(f"❌ Erro ao limpar o campo1: {e}")


campo2 = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable((By.XPATH, '//*[@id="to"]'))
)

# Clica e limpa com CTRL+A + BACKSPACE
try:
    campo2.click()
    campo2.send_keys(Keys.CONTROL + "a")
    campo2.send_keys(Keys.BACKSPACE)
    print("✅ campo2 'from' limpo com sucesso.")
except Exception as e:
    print(f"❌ Erro ao limpar o campo1: {e}")

apply = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable((By.XPATH, '//*[@id="apply"]'))
)  
apply.click() 

# Datas de início e fim da análise
data_inicio = datetime(2025, 7, 1)
data_fim_total = datetime(2025, 7, 31)
intervalo = timedelta(days=2)

# Armazena todos os dados
hosts = []
problems = []

# Loop pelos intervalos de 2 dias
data_atual = data_inicio
while data_atual <= data_fim_total:
    inicio_str = data_atual.strftime('%Y-%m-%d 00:00:00')
    fim_str = (data_atual + intervalo - timedelta(seconds=1)).strftime('%Y-%m-%d 23:59:00')
    
    print(f"🔍 Coletando dados de {inicio_str} até {fim_str}")

    # Preenche os campos de data
    campos_data = driver.find_elements(By.CLASS_NAME, "calendar-control")
    campo_inicio = campos_data[0]
    campo_fim = campos_data[1]

    campo_inicio.clear()
    campo_inicio.send_keys(inicio_str)
    campo_fim.clear()
    campo_fim.send_keys(fim_str)
    campo_fim.send_keys(Keys.ENTER)

    time.sleep(5)  # Espera o filtro aplicar

    # Coleta dados com paginação
    while True:
        time.sleep(5)
        elements = driver.find_elements(By.CLASS_NAME, "link-action.wordbreak")
        for i in range(0, len(elements), 2):
            host = elements[i].text
            problem = elements[i + 1].text if i + 1 < len(elements) else ""
            hosts.append(host)
            problems.append(problem)

        print(f"📄 Coletados {len(hosts)} hosts até agora.")

        try:
            next_button = driver.find_element(By.CLASS_NAME, "arrow-right")
            next_button.click()
            time.sleep(10)  # Espera para carregar nova página
        except NoSuchElementException:
            print("⛔ Não há mais páginas neste intervalo.")
            break

    data_atual += intervalo

# Cria e salva a planilha
df = pd.DataFrame({'Host': hosts, 'Problem': problems})
df.to_excel('zabbix_problems.xlsx', index=False)
print("✅ Planilha final salva com sucesso como 'zabbix_problems.xlsx'")

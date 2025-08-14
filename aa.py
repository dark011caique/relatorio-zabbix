from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime, timedelta
import pandas as pd
import subprocess
import time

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

# URL fixa do Zabbix
zabbix_url = "http://radar.adiq.local/zabbix/zabbix.php?show=2&name=&severities%5B4%5D=4&severities%5B5%5D=5&inventory%5B0%5D%5Bfield%5D=type&inventory%5B0%5D%5Bvalue%5D=&evaltype=0&tags%5B0%5D%5Btag%5D=&tags%5B0%5D%5Boperator%5D=0&tags%5B0%5D%5Bvalue%5D=&show_tags=3&tag_name_format=0&tag_priority=&show_opdata=0&show_timeline=1&filter_name=&filter_show_counter=0&filter_custom_time=0&sort=clock&sortorder=DESC&age_state=0&show_suppressed=0&unacknowledged=0&compact_view=0&details=0&highlight_row=0&action=problem.view"

# Datas de início e fim da análise
data_inicio = datetime(2025, 7, 1)
data_fim_total = datetime(2025, 7, 30)
intervalo = timedelta(days=2)

# Armazena todos os dados
hosts = []
problems = []

# Loop pelos intervalos de 2 dias
data_atual = data_inicio
while data_atual <= data_fim_total:
    inicio_str = data_atual.strftime('%Y-%m-%d 00:00:00')
    fim_str = (data_atual + intervalo - timedelta(seconds=1)).strftime('%Y-%m-%d 23:59:59')

    print(f"\n🔄 Reiniciando página para datas: {inicio_str} → {fim_str}")
    driver.get(zabbix_url)

    # Aguarda carregamento dos elementos
    WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "from")))
    WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "to")))
    WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "apply")))

    # Preenche os campos de data
    campo1 = driver.find_element(By.ID, "from")
    campo1.click()
    campo1.send_keys(Keys.CONTROL + "a", Keys.BACKSPACE)
    campo1.send_keys(inicio_str)

    campo2 = driver.find_element(By.ID, "to")
    campo2.click()
    campo2.send_keys(Keys.CONTROL + "a", Keys.BACKSPACE)
    campo2.send_keys(fim_str)

    # Clica no botão apply
    apply = driver.find_element(By.ID, "apply")
    apply.click()

    # Espera os resultados carregarem
    time.sleep(5)

    # Coleta os dados paginando
    while True:
        time.sleep(3)
        elements = driver.find_elements(By.CLASS_NAME, "link-action.wordbreak")

        for i in range(0, len(elements), 2):
            host = elements[i].text.strip()
            problem = elements[i + 1].text.strip() if i + 1 < len(elements) else ""
            hosts.append(host)
            problems.append(problem)

        print(f"📄 Página com {len(elements)//2} registros coletados. Total até agora: {len(hosts)}")

        try:
            next_button = driver.find_element(By.CLASS_NAME, "arrow-right")
            if "disabled" in next_button.get_attribute("class"):
                print("⛔ Botão 'arrow-right' desativado. Última página.")
                break
            next_button.click()
            time.sleep(5)
        except NoSuchElementException:
            print("⛔ Não encontrou botão 'arrow-right'. Última página.")
            break

    # Avança para o próximo intervalo
    data_atual += intervalo

# Cria e salva a planilha
df = pd.DataFrame({'Host': hosts, 'Problem': problems})
df.to_excel('zabbix_problems.xlsx', index=False)
print("\n✅ Planilha final salva com sucesso como 'zabbix_problems.xlsx'")

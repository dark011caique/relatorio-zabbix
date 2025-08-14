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
campo2 = WebDriverWait(driver, 10).until(
    EC.element_to_be_clickable((By.XPATH, '//*[@id="to"]'))
)

# Clica e limpa com CTRL+A + BACKSPACE
try:
    campo1.click()
    campo1.send_keys(Keys.CONTROL + "a")
    campo1.send_keys(Keys.BACKSPACE)
    print("✅ campo1 'from' limpo com sucesso.")
    campo2.click()
    campo2.send_keys(Keys.CONTROL + "a")
    campo2.send_keys(Keys.BACKSPACE)
    print("✅ campo1 'from' limpo com sucesso.")
except Exception as e:
    print(f"❌ Erro ao limpar o campo1: {e}")
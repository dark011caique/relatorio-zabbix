from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys 
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import NoSuchElementException
# from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException
# from PIL import  Image
# import win32clipboard  # Biblioteca para copiar a imagem para a área de transferência
# from datetime import datetime, timedelta
from time import sleep
# import time
# import customtkinter as ctk
# from CTkMessagebox import CTkMessagebox
# from tkinter import filedialog, messagebox
import pandas as pd
# from collections import Counter
import subprocess
# import re
# import io
# import os
# import pyperclip
# import logging
# import threading
import time

def chrome():
    chrome_user_data_dir = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

    options = webdriver.ChromeOptions()
    options.add_experimental_option("debuggerAddress", "localhost:9222")
    options.add_argument(f"user-data-dir={chrome_user_data_dir}")

    driver = None  # 🔸 Define driver no escopo externo

    try: 
        driver = webdriver.Chrome(options=options)
        print("Entrou no navegador já aberto")
    except Exception:
        print("Falha ao conectar. Tentando abrir o Chrome no modo de depuração...")
        chrome_user_data_dir = r"C:\Users\Win10\AppData\Local\Google\Chrome\User Data"
        chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

        chrome_command = f'"{chrome_path}" --remote-debugging-port=9222 --user-data-dir="C:\\ChromeDebug"'

        try:
            subprocess.Popen(chrome_command, shell=True)
        except Exception as e:
            print(f"Erro ao abrir o Chrome: {e}")
            return None  # Caso falhe, retorna None

        sleep(2)

        options = webdriver.ChromeOptions()
        options.add_experimental_option("debuggerAddress", "localhost:9222")
        options.add_argument(f"user-data-dir={chrome_user_data_dir}")

        driver = webdriver.Chrome(options=options)
    
    return driver  # 🔸 Retorna o driver para uso externo

driver = chrome()

driver.get("http://radar.adiq.local/zabbix/zabbix.php?show=2&name=&severities%5B4%5D=4&severities%5B5%5D=5&inventory%5B0%5D%5Bfield%5D=type&inventory%5B0%5D%5Bvalue%5D=&evaltype=0&tags%5B0%5D%5Btag%5D=&tags%5B0%5D%5Boperator%5D=0&tags%5B0%5D%5Bvalue%5D=&show_tags=3&tag_name_format=0&tag_priority=&show_opdata=0&show_timeline=1&filter_name=&filter_show_counter=0&filter_custom_time=0&sort=clock&sortorder=DESC&age_state=0&show_suppressed=0&unacknowledged=0&compact_view=0&details=0&highlight_row=0&action=problem.view")

# Aguarde a página carregar se necessário
sleep(5)

# Captura todos os elementos com a classe "link-action wordbreak"
elements = driver.find_elements(By.CLASS_NAME, "link-action.wordbreak")

# Inicializa listas para armazenar Hosts e Problems
hosts = []
problems = []

while True:
    time.sleep(5)  # Espera o carregamento da página (pode ser substituído por WebDriverWait)

    # 🟢 Coleta os elementos da página atual
    elements = driver.find_elements(By.CLASS_NAME, "link-action.wordbreak")

    for i in range(0, len(elements), 2):
        host = elements[i].text
        problem = elements[i + 1].text if i + 1 < len(elements) else ""
        hosts.append(host)
        problems.append(problem)

    print(f"Coletados {len(hosts)} Hosts até agora.")

    # 🔁 Verifica se há botão 'arrow-right' para ir à próxima página
    try:
        next_button = driver.find_element(By.CLASS_NAME, "arrow-right")
        print("Botão 'arrow-right' encontrado. Indo para a próxima página ...")
        
        next_button.click()
        time.sleep(10)  # Espera 10 minutos
    except NoSuchElementException:
        print("Não há mais botão 'arrow-right'. Coleta finalizada.")
        break

# 📝 Cria a planilha com todos os dados
df = pd.DataFrame({'Host': hosts, 'Problem': problems})
df.to_excel('zabbix_problems.xlsx', index=False)
print("✅ Planilha final criada com sucesso!")

import os
from datetime import datetime
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

url = "https://www.agrolink.com.br/regional/ma/balsas/cotacoes"

opcoes = Options()
opcoes.add_argument("--headless=new")
opcoes.add_argument("--disable-gpu")
opcoes.add_argument("--window-size=1920,1080")
opcoes.add_argument("--no-sandbox")
opcoes.add_argument("--disable-dev-shm-usage")

navegador = webdriver.Chrome(options=opcoes)
navegador.set_page_load_timeout(60)
navegador.get(url)

try:
    botao_pular = WebDriverWait(navegador, 10).until(
        EC.element_to_be_clickable((By.CLASS_NAME, "agk-tour-pular"))
    )
    navegador.execute_script("arguments[0].click();", botao_pular)
except Exception:
    pass

tabela = WebDriverWait(navegador, 20).until(
    EC.presence_of_element_located((By.TAG_NAME, "table"))
)
WebDriverWait(navegador, 20).until(
    EC.presence_of_element_located((By.XPATH, "//td[contains(text(),'Soja')]"))
)
linhas = tabela.find_elements(By.TAG_NAME, "tr")

cotacoes = {}
for linha in linhas:
    coluna = [c.get_attribute("textContent").strip()
              for c in linha.find_elements(By.TAG_NAME, "td")]
    if len(coluna) >= 6:
        produto, preco, atualizacao = coluna[1], coluna[3], coluna[5]

        if "Soja em Grão" in produto and "Soja" not in cotacoes:
            cotacoes["Soja"] = {"produto": produto, "preco": preco, "data": atualizacao}
        elif "Milho Seco" in produto and "Milho" not in cotacoes:
            cotacoes["Milho"] = {"produto": produto, "preco": preco, "data": atualizacao}

navegador.quit()

data_coleta = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
preco_soja = float(cotacoes["Soja"]["preco"].replace(",", "."))
preco_milho = float(cotacoes["Milho"]["preco"].replace(",", "."))
print(f"Coleta em {data_coleta} -> Soja: {preco_soja} / Milho: {preco_milho}")

arquivo_historico = "historico_cotacoes_balsas.csv"
novos_dados = pd.DataFrame([
    {
        "data_coleta": data_coleta,
        "produto": "Soja em Grão Sc 60Kg",
        "data_cotacao": cotacoes["Soja"]["data"],
        "preco": preco_soja
    },
    {
        "data_coleta": data_coleta,
        "produto": "Milho Seco Sc 60Kg",
        "data_cotacao": cotacoes["Milho"]["data"],
        "preco": preco_milho
    }
])

if not os.path.exists(arquivo_historico):
    df_historico = novos_dados
else:
    df_antigo = pd.read_csv(arquivo_historico)
    df_historico = pd.concat([df_antigo, novos_dados], ignore_index=True)
    df_historico = df_historico.drop_duplicates(subset=["produto", "data_cotacao"], keep="first")

df_historico.to_csv(arquivo_historico, index=False)

arquivo_30_dias = "cotacoes_30_dias.csv"
df_30_dias = df_historico.tail(60)
df_30_dias.to_csv(arquivo_30_dias, index=False)
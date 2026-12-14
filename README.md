# 🌾 Robô de Cotações Agrícolas — Balsas-MA (Soja e Milho)

Automação em Python desenvolvida para coletar diariamente as cotações do mercado físico de **Soja em Grão (Sc 60kg)** e **Milho Seco (Sc 60kg)** na praça de **Balsas - MA** (região do MATOPIBA), mantendo uma base histórica limpa e atualizada automaticamente na nuvem.

---

## 🎯 Problema Resolvido & Decisões de Arquitetura
* **Acesso direto à fonte regional:** Em vez de navegar por múltiplos filtros ou `iframes` a partir da página inicial (o que aumenta pontos de falha), o robô acessa diretamente a URL regional de Balsas-MA no portal Agrolink.
* **Resiliência na extração:** Utiliza `WebDriverWait` adaptativo, fallback de clique via JavaScript para contornar modais de tutorial e leitura direta via `textContent` para garantir precisão mesmo em modo invisível (`--headless=new`).
* **Prevenção de duplicatas (Idempotência):** Antes de gravar novos registros, o script verifica se o par `(produto, data_cotacao)` já existe no histórico, evitando duplicações em fins de semana ou execuções múltiplas no mesmo dia.
* **Dupla camada de dados:**
  * `historico_cotacoes_balsas.csv`: Base histórica completa acumulada ao longo do tempo.
  * `cotacoes_30_dias.csv`: Janela móvel contendo apenas os 30 registros mais recentes de cada cultura, ideal para análises rápidas e dashboards leves.

---

## 🛠️ Tecnologias Utilizadas
* **Python 3.11+**
* **Selenium:** Automação web em modo *headless*.
* **Pandas:** Limpeza, conversão de tipos (`float`), deduplicação e persistência em CSV.
* **GitHub Actions:** Orquestração agendada na nuvem (execução diária às 19h17 BRT, logo após o fechamento do mercado físico).

---

## 📂 Estrutura do Projeto
```text
robo-cotacoes-balsas/
├── .github/workflows/main.yml     # Pipeline automatizado no GitHub Actions
├── scraper.py                     # Script principal de coleta e tratamento
├── requirements.txt               # Dependências do projeto
├── historico_cotacoes_balsas.csv  # Histórico completo de cotações
├── cotacoes_30_dias.csv           # Recorte recente (últimos 30 dias por cultura)
└── README.md                      # Documentação do projeto
```
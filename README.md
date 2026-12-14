# Datapilot

Projeto desenvolvido no Bootcamp DIO - Dados com Python e IA

O **Datapilot** é um painel de vendas que utiliza Python com opção de chat, onde um agente de IA responde suas perguntas por meio de métricas. Os dados concedidos ao app foram obtidos através de uma planilha de vendas no formato CSV.

As etapas de desenvolvimento são as seguintes:
- Os dados passam pela pipeline ETL,  métricas são construídas,  o painel é feito pelo **Streamlit** e os gráficos pelo **Plotly**;
- O arquivo app.py é rodado pelo **localtunnel**; 
- O agente de IA vem de um modelo copiado do **OpenRouter**, um arquivo .env é salvo com  o modelo de inteligencia artificial; 
- Ferramentas implementadas para consulta do agente: resumo das vendas, faturamento mensal e taxa percentual de cancelamento de pedidos.

Ao final, foram adicionados um arquivo README.md e prints da tela do app ao portifólio do projeto.

Estrutura do Projeto:

datapilot/
├── data/
│   └── vendas_produtos.csv
├── data_processed/
│   └── vendas_produtos.csv
├── src/
│   ├── app.py
│   ├── llm.py
│   ├── metrics.py
│   └── preprocess.py
├── main.py
├── .env
├── .toml
├── README.md
└── uv.lock

Prints de tela do app:

<img width="1280" height="1024" alt="Captura de Tela (1039)" src="https://github.com/user-attachments/assets/727ac7b1-74f1-4c3d-8e54-0a5b0f1c7eae" />

<img width="1280" height="1024" alt="Captura de Tela (1040)" src="https://github.com/user-attachments/assets/cb64ef10-aedc-44a4-92c3-6f6afc3217db" 

  <img width="1280" height="1024" alt="Captura de Tela (1041)" src="https://github.com/user-attachments/assets/da0d60e7-3dd9-487e-9a75-25df188ffae9" />

  <img width="1280" height="1024" alt="Captura de Tela (1042)" src="https://github.com/user-attachments/assets/349732db-9569-4660-b0db-54be457353d0" />

  <img width="1280" height="1024" alt="Captura de Tela (1043)" src="https://github.com/user-attachments/assets/7415d52d-293d-4488-b8b0-1bbefe09ca0e" />

  <img width="1280" height="1024" alt="Captura de Tela (1038)" src="https://github.com/user-attachments/assets/9c6956a6-a3bf-4cc9-89d5-9a0c846d5e0d" />






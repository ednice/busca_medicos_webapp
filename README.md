# Validador de Médicos — WebApp Streamlit

Valida médicos a partir de nome completo e CRM, consultando os portais CFM e CNES, com exportação de resultados em Excel.

## Requisitos
- Python 3.10+
- Git (opcional)
- Conexão com internet

## Instalação
1. Clone ou baixe este repositório.
2. Abra o terminal na pasta do projeto.
3. Crie um venv:
   python -m venv venv
4. Ative o venv:
   - Windows PowerShell: '.\venv\Scripts\Activate.ps1'
   - CMD: '.\venv\Scripts\activate.bat'
   - macOS/Linux: 'source venv/bin/activate'
5. Instale dependências:
   pip install -r requirements.txt
6. Rode o app:
   streamlit run streamlit_app.py

## Uso
- Faça upload de CSV/Excel com colunas: nome_completo e crm.
- Clique em Processar arquivo.
- Baixe o resultado em Excel.

## Deploy Streamlit Cloud
1. Crie uma conta: https://share.streamlit.io/
2. Conecte com este repositório GitHub.
3. Configure branch e streamlit_app.py.
4. Clique em Deploy.

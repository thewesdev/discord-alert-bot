# Kabum Alert Price Bot

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)![Selenium](https://img.shields.io/badge/Selenium-43B02A.svg?style=for-the-badge&logo=Selenium&logoColor=white)![Made with discord.py](https://img.shields.io/badge/discord.py-%237289DA.svg?style=for-the-badge&logo=discord&logoColor=white)![Sqlite3](https://img.shields.io/badge/SQLite-003B57.svg?style=for-the-badge&logo=SQLite&logoColor=white)![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)

Um bot de Discord que realiza **scraping de ofertas** da Kabum e envia notificações automáticas para canais configurados em servidores do Discord.  
O projeto integra **Python, SQLite, Playwright e discord.py** para fornecer alertas em tempo real de promoções, evitando notificações duplicadas.

## 🚀 Funcionalidades

- **Scraping automático** de produtos na Kabum a cada 12 horas.
- **Filtro inteligente** para não enviar produtos repetidos.
- **Banco de dados SQLite** para armazenar:
  - Produtos encontrados
  - Canais registrados para receber notificações
  - Histórico de envios
- **Envio de mensagens formatadas** (embeds) para o Discord.
- **Configuração por servidor** via comandos no Discord.

## 🛠 Tecnologias Utilizadas

- [Python 3.13+](https://www.python.org/)
- [discord.py](https://discordpy.readthedocs.io/) — integração com o Discord
- [Selenium](https://www.selenium.dev/) — automação de scraping
- [SQLite3](https://www.sqlite.org/) — banco de dados leve e local
- [asyncio](https://docs.python.org/3/library/asyncio.html) — execução assíncrona

## 🚀 Como executar

```bash
git clone https://github.com/thewesdev/discord-alert-bot.git
cd discord-alert-bot
python -m venv venv
# source venv/bin/activate # Linux
# venv\Scripts\activate    # Windows
pip install -r requirements.txt
touch .env
echo "DISCORD_TOKEN=seu_token_aqui" > .env
python main.py
```
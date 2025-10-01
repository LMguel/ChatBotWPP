# 🤖 ChatBot WhatsApp - Sistema de Agendamento

Sistema completo de agendamento via WhatsApp com IA integrada, suporte para múltiplas empresas e integração com calendários.

## 🚀 Funcionalidades

- ✅ **Chat Bot Inteligente** - Processa linguagem natural
- ✅ **Multi-Empresa** - Um sistema para várias empresas
- ✅ **Banco de Dados** - SQLite automático
- ✅ **Integração Calendário** - Google Calendar, Outlook
- ✅ **Webhook WhatsApp** - Twilio/WhatsApp Business
- ✅ **Validações** - Horários, disponibilidade, dados

## 📁 Estrutura do Projeto

```
📄 main.py                      # Menu principal do sistema
📄 chat_bot.py                 # Chat bot simples para testes
📄 sistema_multi_empresa.py    # Sistema completo multi-empresa
📄 calendario_integration.py   # Integração com calendários
📄 mvp_melhorado_producao.py  # Código base melhorado
📄 requirements.txt           # Dependências Python
📄 GUIA_COMPLETO.md           # Documentação completa
```

## 🎯 Como Usar

### 1. Instalação
```bash
git clone https://github.com/LMguel/ChatBotWPP.git
cd ChatBotWPP
pip install -r requirements.txt
```

### 2. Teste Rápido
```bash
python main.py
```
Escolha uma das opções:
- **1** - Chat Bot Simples (teste interativo)
- **2** - Sistema Multi-Empresa (demonstração completa)
- **3** - Testes Automatizados

### 3. Exemplos de Uso

#### Chat Bot:
```
👤 "Quero agendar"
🤖 Lista horários: 1) 09:00  2) 14:00  3) 16:00
👤 "2"
🤖 "Agendamento confirmado para 14:00!"
```

#### Multi-Empresa:
- Cada empresa tem seu próprio número WhatsApp
- Serviços e horários personalizados
- Agendamentos independentes

## 🏢 Sistema Multi-Empresa

### Cadastrar Nova Empresa:
```python
from sistema_multi_empresa import SistemaMultiEmpresa

sistema = SistemaMultiEmpresa()
sistema.cadastrar_empresa({
    'nome': 'Minha Empresa',
    'telefone': '+5511999999999',
    'email': 'contato@empresa.com',
    'servicos': ['Corte', 'Escova', 'Pintura'],
    'horario_abertura': '08:00',
    'horario_fechamento': '18:00'
})
```

### Processar Mensagens WhatsApp:
```python
resposta = sistema.processar_webhook_whatsapp(
    from_number="+5511888888888",  # Cliente
    to_number="+5511999999999",    # Empresa
    body="Quero agendar um corte"
)
```

## 📅 Integração com Calendário

### Google Calendar:
1. Configure API: https://console.cloud.google.com/
2. Baixe `credentials.json`
3. Use:
```python
from calendario_integration import BotComCalendario

bot = BotComCalendario("Meu Salão", "google")
resultado = bot.processar_agendamento({
    'data': '2025-10-02',
    'horario': '14:00',
    'nome': 'Cliente',
    'email': 'cliente@email.com'
})
```

## 🔗 Integração WhatsApp (Produção)

### Webhook Twilio:
```python
from fastapi import FastAPI, Request
from sistema_multi_empresa import SistemaMultiEmpresa

app = FastAPI()
sistema = SistemaMultiEmpresa()

@app.post("/webhook/whatsapp")
async def webhook_whatsapp(request: Request):
    form = await request.form()
    
    from_number = form.get('From', '').replace('whatsapp:', '')
    to_number = form.get('To', '').replace('whatsapp:', '')
    body = form.get('Body', '')
    
    resposta = sistema.processar_webhook_whatsapp(from_number, to_number, body)
    
    from twilio.twiml.messaging_response import MessagingResponse
    resp = MessagingResponse()
    resp.message(resposta)
    return str(resp)
```

### Variáveis de Ambiente (.env):
```env
OPENAI_API_KEY=sua_chave_openai
TWILIO_ACCOUNT_SID=seu_account_sid
TWILIO_AUTH_TOKEN=seu_auth_token
GOOGLE_CREDENTIALS_PATH=credentials.json
```

## 📦 Deploy

### Heroku:
```bash
echo "web: uvicorn main:app --host=0.0.0.0 --port=\${PORT:-5000}" > Procfile
git push heroku main
```

### Railway/Vercel:
- Upload dos arquivos
- Configure variáveis de ambiente
- Deploy automático

## 🧪 Testes

```bash
# Teste chat bot
python teste_chat_corrigido.py

# Teste sistema completo
python teste_multi_corrigido.py

# Menu interativo
python main.py
```

## 📊 Funcionalidades Avançadas

- **IA Integrada** - OpenAI para processamento de linguagem natural
- **Validações** - Horários futuros, disponibilidade, horário comercial
- **Contexto de Conversa** - Sistema lembra estado da conversa
- **Banco de Dados** - SQLite automático, PostgreSQL opcional
- **Logs** - Sistema completo de logging
- **Multi-idioma** - Estrutura preparada para internacionalização

## 🤝 Contribuição

1. Fork o projeto
2. Crie sua feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🆘 Suporte

- 📖 Documentação completa: `GUIA_COMPLETO.md`
- 💬 Issues: https://github.com/LMguel/ChatBotWPP/issues
- 📧 Email: [seu-email@exemplo.com]

---

**Desenvolvido com ❤️ para facilitar agendamentos via WhatsApp**
# 📋 SISTEMA DE AGENDAMENTO VIA WHATSAPP - VERSÃO FINAL

## 📁 **ARQUIVOS DO PROJETO**

### ✅ **ESSENCIAIS** (núcleo do sistema):
```
📄 sistema_multi_empresa.py     # Sistema completo multi-empresa (PRINCIPAL)
📄 chat_bot.py                  # Chat bot simples para testes
📄 calendario_integration.py    # Integração com Google Calendar/Outlook
📄 mvp_melhorado_producao.py   # Código base original melhorado
📄 requirements.txt            # Dependências Python
```

### 🧪 **TESTES** (para validar funcionamento):
```
📄 teste_chat_corrigido.py     # Teste do chat bot
📄 teste_multi_corrigido.py    # Teste sistema multi-empresa
```

### 📖 **DOCUMENTAÇÃO**:
```
📄 GUIA_COMPLETO.md            # Este guia
```

### 🗃️ **DADOS**:
```
📁 .venv/                      # Ambiente virtual Python
📄 agendamentos.db             # Banco de dados SQLite
📄 agendamentos.log            # Logs do sistema
```

---

## 🚀 **COMO USAR O SISTEMA**

### 1️⃣ **Teste Rápido - Chat Simples**
```powershell
python chat_bot.py
```
- Digite nome do estabelecimento
- Teste: "Quero agendar" → Escolha número → Confirmação!

### 2️⃣ **Sistema Completo - Multi-Empresa**
```powershell
python sistema_multi_empresa.py
```
- Vê exemplo de 3 empresas diferentes funcionando
- Cada uma com seus próprios serviços e horários

### 3️⃣ **Testes Automatizados**
```powershell
python teste_chat_corrigido.py      # Testa chat básico
python teste_multi_corrigido.py     # Testa sistema completo
```

---

## 🏢 **SISTEMA MULTI-EMPRESA**

### **Funcionalidades:**
- ✅ **Múltiplas empresas** em um único sistema
- ✅ **Banco SQLite automático** (sem configuração)
- ✅ **Webhook único** que roteia mensagens para empresa correta
- ✅ **Agendamentos independentes** por empresa
- ✅ **Horários e serviços personalizados**

### **Fluxo Correto:**
1. Cliente: "Quero agendar" 
2. Bot: Lista horários (1, 2, 3, 4, 5...)
3. Cliente: "2" (escolhe segundo horário)
4. Bot: "Agendamento confirmado!"

### **Cadastrar Nova Empresa:**
```python
from sistema_multi_empresa import SistemaMultiEmpresa

sistema = SistemaMultiEmpresa()
sistema.cadastrar_empresa({
    'nome': 'Minha Empresa',
    'telefone': '+5511999999999',
    'email': 'contato@empresa.com',
    'endereco': 'Rua das Flores, 123',
    'servicos': ['Corte', 'Escova', 'Pintura'],
    'horario_abertura': '08:00',
    'horario_fechamento': '18:00'
})
```

---

## 📅 **INTEGRAÇÃO COM CALENDÁRIO**

### **Google Calendar:**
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

---

## 🔗 **INTEGRAÇÃO WHATSAPP (PRODUÇÃO)**

### **Webhook Twilio:**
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
    
    # Sistema roteia automaticamente para empresa correta
    resposta = sistema.processar_webhook_whatsapp(from_number, to_number, body)
    
    from twilio.twiml.messaging_response import MessagingResponse
    resp = MessagingResponse()
    resp.message(resposta)
    return str(resp)
```

### **Variáveis de Ambiente (.env):**
```env
OPENAI_API_KEY=sua_chave_openai
TWILIO_ACCOUNT_SID=seu_account_sid
TWILIO_AUTH_TOKEN=seu_auth_token
GOOGLE_CREDENTIALS_PATH=credentials.json
```

---

## 🎯 **EXEMPLOS PRÁTICOS**

### **Chat Bot Funcionando:**
```
👤 "Oi" 
🤖 Boas-vindas personalizadas

👤 "Quero agendar"
🤖 Lista de horários:
    *1.* 🌅 09:00
    *2.* 🌅 10:00
    *3.* ☀️ 14:00

👤 "2"
🤖 "Agendamento confirmado para 10:00!"

👤 "Quero agendar amanhã às 15:30"
🤖 "Agendamento confirmado para amanhã 15:30!" (direto)
```

### **Sistema Multi-Empresa:**
- **Salão Beleza** (+5511999999001) → Corte, Escova, Coloração
- **Clínica Dr. Silva** (+5511999999002) → Consultas, Exames
- **Pet Shop** (+5511999999003) → Banho, Tosa, Veterinário

Cada um responde diferente conforme seus serviços!

---

## � **INSTALAÇÃO RÁPIDA**

```powershell
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Testar sistema
python teste_chat_corrigido.py

# 3. Usar sistema completo
python sistema_multi_empresa.py

# 4. Chat interativo
python chat_bot.py
```

---

## � **SISTEMA PRONTO!**

### ✅ **O que funciona:**
- Chat bot inteligente
- Múltiplas empresas
- Agendamentos com banco de dados
- Integração com calendários
- Webhooks WhatsApp prontos

### � **Para produção:**
- Configure APIs (OpenAI, Twilio, Google)
- Faça deploy (Heroku, Railway, VPS)
- Configure domínio e SSL

**Sistema 100% funcional e testado!** 🎉
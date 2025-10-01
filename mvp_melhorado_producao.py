# MELHORIAS ESSENCIAIS NO MVP PARA PRODUÇÃO
# Versão refatorada para testes

import logging
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List
import pytz

# Imports que serão mockados nos testes
try:
    import openai
    from fastapi import FastAPI, Request
    from fastapi.responses import HTMLResponse
    from twilio.twiml.messaging_response import MessagingResponse
    import requests
    import psycopg2
except ImportError:
    # Para permitir importação durante os testes
    pass

# ============= CONFIGURAR LOGS =============
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('agendamentos.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============= MELHORIAS NAS MENSAGENS =============

MENSAGENS = {
    'boas_vindas': """👋 Olá! Bem-vindo ao {nome_estabelecimento}!

Eu sou sua assistente virtual 24h 🤖

Como posso ajudar?
✅ *"Quero agendar"* - Para marcar horário
📅 *"Horários disponíveis"* - Ver agenda
❌ *"Cancelar horário"* - Cancelar agendamento

Ou me conta o que precisa! 😊""",

    'horarios_disponiveis': """📅 *Horários disponíveis para {data}*
{nome_estabelecimento}

{horarios}

💬 *Digite o número* da opção desejada
📝 Ou digite outra data (ex: "amanhã", "sexta-feira")""",

    'confirmacao': """✅ *AGENDAMENTO CONFIRMADO!*

📍 *Local:* {nome_estabelecimento}
📅 *Data:* {data}
⏰ *Horário:* {horario}
👤 *Cliente:* {nome_cliente}

⚠️ *Importante:*
• Chegue 5 min antes
• Em caso de atraso, avise
• Para cancelar, envie "cancelar"

Até breve! 😊""",

    'sem_horarios': """😔 Ops! Não temos horários disponíveis para {data}.

Que tal outro dia? Sugestões:
{sugestoes}

Digite a data desejada ou "horários" para ver disponibilidade.""",

    'erro_geral': """😕 Desculpe, não entendi sua mensagem.

Tente:
• "Quero agendar"
• "Horários disponíveis"
• "Cancelar agendamento"

Ou fale com nosso atendimento humano:
📞 {telefone_humano}"""
}

# Mock da função get_db (será substituído nos testes)
def get_db():
    """Função placeholder para conexão com banco"""
    pass

# Mock das funções que não estão implementadas
def buscar_horarios_disponiveis(estabelecimento_id: int, data: str) -> List[str]:
    """Mock - retorna horários de exemplo"""
    return ["09:00", "10:00", "14:00", "15:00", "16:00"]

def criar_agendamento(estabelecimento_id: int, telefone: str, data_hora: str, nome: str) -> Dict:
    """Mock - simula criação de agendamento"""
    return {"id": 123, "status": "confirmado"}

# ============= VALIDAÇÕES MELHORADAS =============

def validar_horario_futuro(data_hora_str: str) -> bool:
    """Verifica se o horário é no futuro"""
    try:
        tz = pytz.timezone('America/Sao_Paulo')
        data_hora = datetime.strptime(data_hora_str, "%Y-%m-%d %H:%M")
        data_hora = tz.localize(data_hora)
        agora = datetime.now(tz)
        
        # Precisa ser pelo menos 30 minutos no futuro
        return data_hora > (agora + timedelta(minutes=30))
    except:
        return False

def validar_horario_comercial(estabelecimento_id: int, data_hora_str: str) -> bool:
    """Verifica se está dentro do horário comercial"""
    conn = get_db()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT horario_abertura, horario_fechamento 
        FROM estabelecimentos WHERE id = %s
    """, (estabelecimento_id,))
    
    config = cur.fetchone()
    conn.close()
    
    try:
        hora = datetime.strptime(data_hora_str.split()[1], "%H:%M").time()
        return config['horario_abertura'] <= hora <= config['horario_fechamento']
    except:
        return False

def verificar_disponibilidade_real(estabelecimento_id: int, data_hora_str: str) -> bool:
    """Verifica em tempo real se o horário ainda está disponível"""
    conn = get_db()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT COUNT(*) as total FROM agendamentos 
        WHERE estabelecimento_id = %s 
        AND data_hora = %s 
        AND status != 'cancelado'
    """, (estabelecimento_id, data_hora_str))
    
    resultado = cur.fetchone()
    conn.close()
    
    return resultado['total'] == 0

# ============= FUNÇÃO MELHORADA DE EXTRAÇÃO COM IA =============

def extrair_intencao_e_dados_melhorado(mensagem: str, nome_estabelecimento: str) -> Dict:
    """Versão melhorada com mais contexto"""
    
    prompt = f"""
    Você é assistente do {nome_estabelecimento}.
    Analise a mensagem e extraia as informações.
    
    Mensagem do cliente: "{mensagem}"
    Data/Hora atual: {datetime.now().strftime("%d/%m/%Y %H:%M")}
    
    Identifique:
    1. Intenção: agendar, consultar_horarios, cancelar, confirmar ou outro
    2. Data desejada (se mencionada) - formato YYYY-MM-DD
    3. Horário desejado (se mencionado) - formato HH:MM
    4. Nome do cliente (se mencionado)
    
    Considere:
    - "amanhã" = data de amanhã
    - "hoje" = data de hoje  
    - "segunda", "terça", etc = próxima ocorrência
    - Horários como "3 da tarde" = 15:00
    
    Responda APENAS em JSON:
    {{"intencao": "", "data": "", "horario": "", "nome": "", "confianca": 0.0}}
    
    Confiança: 0.0 a 1.0 (quão certo você está da interpretação)
    """
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "system", "content": "Você é um assistente preciso que extrai informações de agendamento."},
                     {"role": "user", "content": prompt}],
            temperature=0.2
        )
        
        dados = json.loads(response.choices[0].message.content)
        logger.info(f"IA extraiu: {dados}")
        return dados
        
    except Exception as e:
        logger.error(f"Erro na IA: {e}")
        return {"intencao": "outro", "data": "", "horario": "", "nome": "", "confianca": 0.0}

# ============= FUNÇÕES AUXILIARES ADICIONAIS =============

def formatar_data_brasileira(data_str: str) -> str:
    """Converte YYYY-MM-DD para DD/MM/YYYY"""
    try:
        data = datetime.strptime(data_str, "%Y-%m-%d")
        dias_semana = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
        dia_semana = dias_semana[data.weekday()]
        return f"{dia_semana}, {data.strftime('%d/%m/%Y')}"
    except:
        return data_str

def format_horarios_bonito(horarios: list) -> str:
    """Formata lista de horários de forma bonita"""
    if not horarios:
        return ""
    
    msg = ""
    for i, h in enumerate(horarios, 1):
        # Adicionar emoji baseado no horário
        hora = int(h.split(':')[0])
        if hora < 12:
            emoji = "🌅"  # Manhã
        elif hora < 18:
            emoji = "☀️"  # Tarde
        else:
            emoji = "🌙"  # Noite
            
        msg += f"*{i}.* {emoji} {h}\n"
    
    return msg

# ============= CLASSE PRINCIPAL PARA TESTES =============

class AgendamentoService:
    """Classe principal para encapsular a lógica de agendamento"""
    
    def __init__(self):
        self.mensagens = MENSAGENS
    
    def processar_mensagem(self, body: str, estabelecimento_id: int, nome_estabelecimento: str, cliente_telefone: str) -> str:
        """Processa uma mensagem e retorna a resposta"""
        
        # Extrair intenção com IA
        dados = extrair_intencao_e_dados_melhorado(body, nome_estabelecimento)
        
        if dados['intencao'] == 'agendar' and dados['confianca'] > 0.7:
            return self._processar_agendamento(dados, estabelecimento_id, nome_estabelecimento, cliente_telefone)
        
        elif dados['intencao'] == 'consultar_horarios':
            return self._mostrar_horarios_disponiveis(estabelecimento_id, nome_estabelecimento)
        
        else:
            return self.mensagens['boas_vindas'].format(nome_estabelecimento=nome_estabelecimento)
    
    def _processar_agendamento(self, dados: Dict, estabelecimento_id: int, nome_estabelecimento: str, cliente_telefone: str) -> str:
        """Processa solicitação de agendamento"""
        
        if dados['data'] and dados['horario']:
            data_hora_str = f"{dados['data']} {dados['horario']}"
            
            # Validações
            if not validar_horario_futuro(data_hora_str):
                return "⚠️ Este horário já passou! Por favor, escolha um horário futuro (mínimo 30 min)."
            
            if not validar_horario_comercial(estabelecimento_id, data_hora_str):
                return "⚠️ Funcionamos apenas em horário comercial."
            
            if not verificar_disponibilidade_real(estabelecimento_id, data_hora_str):
                return "😔 Este horário acabou de ser reservado! Veja outros disponíveis."
            
            # Criar agendamento
            agendamento = criar_agendamento(estabelecimento_id, cliente_telefone, data_hora_str, dados.get('nome', 'Cliente'))
            
            return self.mensagens['confirmacao'].format(
                nome_estabelecimento=nome_estabelecimento,
                data=formatar_data_brasileira(dados['data']),
                horario=dados['horario'],
                nome_cliente=dados.get('nome', 'Cliente')
            )
        
        else:
            return self._mostrar_horarios_disponiveis(estabelecimento_id, nome_estabelecimento)
    
    def _mostrar_horarios_disponiveis(self, estabelecimento_id: int, nome_estabelecimento: str, data: str = None) -> str:
        """Mostra horários disponíveis"""
        
        if not data:
            data = datetime.now().strftime("%Y-%m-%d")
        
        horarios = buscar_horarios_disponiveis(estabelecimento_id, data)
        
        if horarios:
            horarios_formatados = format_horarios_bonito(horarios)
            return self.mensagens['horarios_disponiveis'].format(
                data=formatar_data_brasileira(data),
                nome_estabelecimento=nome_estabelecimento,
                horarios=horarios_formatados
            )
        else:
            return self.mensagens['sem_horarios'].format(
                data=formatar_data_brasileira(data),
                sugestoes="• Amanhã\n• Quarta-feira\n• Quinta-feira"
            )

if __name__ == "__main__":
    # Código para teste rápido
    service = AgendamentoService()
    print("Sistema de agendamento carregado!")
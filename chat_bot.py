"""
CHAT INTERATIVO COM O BOT - Versão Simplificada
Execute: python chat_bot.py
"""

import json
from datetime import datetime, timedelta
from typing import Dict

# Simulação das dependências (substitua por reais em produção)
class MockOpenAI:
    @staticmethod
    def process_message(message: str, estabelecimento: str) -> Dict:
        """Simula processamento da OpenAI"""
        message_lower = message.lower()
        
        # Detecção de intenções MELHORADA
        if any(word in message_lower for word in ['agendar', 'marcar', 'horário', 'corte']):
            # Só retorna data/horário se estiver especificado na mensagem
            data_especifica = None
            horario_especifico = None
            
            # Verificar se há data específica na mensagem
            if 'amanha' in message_lower or 'amanhã' in message_lower:
                data_especifica = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
            elif 'hoje' in message_lower:
                data_especifica = datetime.now().strftime('%Y-%m-%d')
            
            # Verificar se há horário específico na mensagem
            import re
            horario_match = re.search(r'(\d{1,2}):?(\d{2})?', message)
            if horario_match:
                hora = int(horario_match.group(1))
                minuto = int(horario_match.group(2)) if horario_match.group(2) else 0
                horario_especifico = f"{hora:02d}:{minuto:02d}"
            
            return {
                'intencao': 'agendar',
                'data': data_especifica,  # Só se foi especificada
                'horario': horario_especifico,  # Só se foi especificado
                'nome': 'Cliente',
                'confianca': 0.9
            }
        elif any(word in message_lower for word in ['disponível', 'horários', 'quando']):
            return {
                'intencao': 'consultar_horarios',
                'data': '',
                'horario': '',
                'nome': '',
                'confianca': 0.8
            }
        else:
            return {
                'intencao': 'outro',
                'data': '',
                'horario': '',
                'nome': '',
                'confianca': 0.3
            }

class ChatBot:
    def __init__(self, estabelecimento_nome: str):
        self.estabelecimento = estabelecimento_nome
        self.openai = MockOpenAI()
        self.contexto_conversa = {}  # Para lembrar o estado da conversa
        
    def processar_mensagem(self, mensagem: str) -> str:
        """Processa mensagem e retorna resposta"""
        dados = self.openai.process_message(mensagem, self.estabelecimento)
        
        # Verificar se é resposta a uma pergunta anterior
        if mensagem.strip().isdigit():
            return self._processar_escolha_numerica(int(mensagem.strip()))
        
        if dados['intencao'] == 'agendar' and dados['confianca'] > 0.7:
            # Só cria agendamento se tiver data E horário específicos
            if dados['data'] and dados['horario']:
                return self._criar_agendamento(dados)
            else:
                # Falta informação - mostrar opções
                return self._solicitar_horario()
        elif dados['intencao'] == 'consultar_horarios':
            return self._mostrar_horarios()
        else:
            return self._mensagem_boas_vindas()
    
    def _solicitar_horario(self) -> str:
        """Solicita escolha de horário"""
        horarios = ["09:00", "10:00", "14:00", "15:00", "16:00"]
        lista = ""
        for i, h in enumerate(horarios, 1):
            emoji = "🌅" if int(h.split(':')[0]) < 12 else "☀️"
            lista += f"*{i}.* {emoji} {h}\n"
        
        # Salvar horários no contexto
        self.contexto_conversa['horarios_disponiveis'] = horarios
        self.contexto_conversa['aguardando'] = 'escolha_horario'
        
        return f"""📅 *Horários disponíveis para HOJE*
{self.estabelecimento}

{lista}
💬 *Digite o NÚMERO* da opção desejada (1 a {len(horarios)})"""

    def _processar_escolha_numerica(self, escolha: int) -> str:
        """Processa quando usuário digita um número"""
        
        if self.contexto_conversa.get('aguardando') == 'escolha_horario':
            horarios = self.contexto_conversa.get('horarios_disponiveis', [])
            
            if 1 <= escolha <= len(horarios):
                horario_escolhido = horarios[escolha - 1]
                
                # Agora sim, criar o agendamento
                dados_agendamento = {
                    'data': datetime.now().strftime('%Y-%m-%d'),
                    'horario': horario_escolhido,
                    'nome': 'Cliente'
                }
                
                # Limpar contexto
                self.contexto_conversa.clear()
                
                return self._criar_agendamento(dados_agendamento)
            else:
                return f"❌ Opção inválida! Digite um número entre 1 e {len(horarios)}"
        
        return "🤔 Não entendi. Como posso ajudar?"
    
    def _criar_agendamento(self, dados: Dict) -> str:
        """Cria um agendamento"""
        return f"""✅ *AGENDAMENTO CONFIRMADO!*

📍 *Local:* {self.estabelecimento}
📅 *Data:* {self._formatar_data(dados['data'])}
⏰ *Horário:* {dados['horario']}
👤 *Cliente:* {dados.get('nome', 'Cliente')}

⚠️ *Importante:*
• Chegue 5 min antes
• Para cancelar, digite "cancelar"

Até breve! 😊"""
    
    def _mostrar_horarios(self) -> str:
        """Mostra horários disponíveis"""
        horarios = ["09:00", "10:00", "14:00", "15:00", "16:00"]
        lista = ""
        for i, h in enumerate(horarios, 1):
            emoji = "🌅" if int(h.split(':')[0]) < 12 else "☀️"
            lista += f"*{i}.* {emoji} {h}\n"
        
        return f"""📅 *Horários disponíveis para HOJE*
{self.estabelecimento}

{lista}
💬 *Digite o número* da opção desejada"""
    
    def _mensagem_boas_vindas(self) -> str:
        """Mensagem de boas-vindas"""
        return f"""👋 Olá! Bem-vindo ao {self.estabelecimento}!

Eu sou sua assistente virtual 24h 🤖

Como posso ajudar?
✅ *"Quero agendar"* - Para marcar horário
📅 *"Horários disponíveis"* - Ver agenda
❌ *"Cancelar horário"* - Cancelar agendamento

Ou me conta o que precisa! 😊"""
    
    def _formatar_data(self, data_str: str) -> str:
        """Formata data para português"""
        try:
            data = datetime.strptime(data_str, "%Y-%m-%d")
            dias = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
            return f"{dias[data.weekday()]}, {data.strftime('%d/%m/%Y')}"
        except:
            return data_str

def chat_interativo():
    """Chat interativo para testar o bot"""
    print("🤖 CHAT COM O BOT - TESTE INTERATIVO")
    print("=" * 50)
    
    # Configurar estabelecimento
    nome_estabelecimento = input("🏪 Nome do seu estabelecimento: ").strip()
    if not nome_estabelecimento:
        nome_estabelecimento = "Salão Teste"
    
    bot = ChatBot(nome_estabelecimento)
    
    print(f"\n💬 Chatbot do {nome_estabelecimento} ativo!")
    print("Digite 'sair' para finalizar\n")
    
    # Mensagem inicial
    print("🤖 Bot:", bot._mensagem_boas_vindas())
    print()
    
    while True:
        try:
            mensagem = input("👤 Você: ").strip()
            
            if mensagem.lower() in ['sair', 'exit', 'quit']:
                print("👋 Chat finalizado!")
                break
            
            if not mensagem:
                print("💡 Digite uma mensagem...")
                continue
            
            # Processar e responder
            resposta = bot.processar_mensagem(mensagem)
            print(f"🤖 Bot: {resposta}")
            print()
            
        except KeyboardInterrupt:
            print("\n👋 Chat finalizado!")
            break
        except Exception as e:
            print(f"❌ Erro: {e}")

if __name__ == "__main__":
    chat_interativo()
"""
INTEGRAÇÃO COM CALENDÁRIO - Google Calendar API
"""

import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional

# Para Google Calendar (instale: pip install google-calendar-api)
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    import pickle
    import os
except ImportError:
    print("Para usar Google Calendar: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib")

class CalendarioManager:
    """Gerenciador de integração com calendários"""
    
    def __init__(self, tipo_calendario: str = "google"):
        self.tipo = tipo_calendario
        self.service = None
        
        if tipo_calendario == "google":
            self._configurar_google_calendar()
        elif tipo_calendario == "outlook":
            self._configurar_outlook()
        # Adicione outros tipos conforme necessário
    
    def _configurar_google_calendar(self):
        """Configura Google Calendar API"""
        SCOPES = ['https://www.googleapis.com/auth/calendar']
        
        creds = None
        # Token salvo anteriormente
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                creds = pickle.load(token)
        
        # Se não há credenciais válidas, solicite autorização
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        'credentials.json', SCOPES)
                    creds = flow.run_local_server(port=0)
                except FileNotFoundError:
                    print("❌ Arquivo credentials.json não encontrado!")
                    print("📝 Baixe em: https://console.cloud.google.com/")
                    return
            
            # Salvar credenciais para próxima execução
            with open('token.pickle', 'wb') as token:
                pickle.dump(creds, token)
        
        try:
            self.service = build('calendar', 'v3', credentials=creds)
        except Exception as e:
            print(f"❌ Erro ao conectar Google Calendar: {e}")
    
    def _configurar_outlook(self):
        """Configura Outlook Calendar (Microsoft Graph)"""
        # Implementar integração com Microsoft Graph API
        print("🔧 Outlook Calendar em desenvolvimento...")
    
    def buscar_horarios_disponiveis(self, 
                                   data_inicio: str, 
                                   data_fim: str,
                                   duracao_minutos: int = 60,
                                   horario_abertura: str = "08:00",
                                   horario_fechamento: str = "18:00") -> List[str]:
        """Busca horários disponíveis no calendário"""
        
        if self.tipo == "google" and self.service:
            return self._buscar_google_calendar(data_inicio, data_fim, duracao_minutos, 
                                              horario_abertura, horario_fechamento)
        else:
            # Fallback: horários padrão
            return self._horarios_padrao(horario_abertura, horario_fechamento)
    
    def _buscar_google_calendar(self, data_inicio: str, data_fim: str, 
                               duracao_minutos: int, abertura: str, fechamento: str) -> List[str]:
        """Busca horários livres no Google Calendar"""
        try:
            # Converter datas
            inicio = datetime.fromisoformat(f"{data_inicio}T{abertura}:00")
            fim = datetime.fromisoformat(f"{data_fim}T{fechamento}:00")
            
            # Buscar eventos existentes
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=inicio.isoformat() + 'Z',
                timeMax=fim.isoformat() + 'Z',
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            eventos = events_result.get('items', [])
            
            # Gerar slots de tempo disponíveis
            horarios_livres = []
            hora_atual = inicio
            
            while hora_atual < fim:
                hora_fim_slot = hora_atual + timedelta(minutes=duracao_minutos)
                
                # Verificar se há conflito com eventos existentes
                conflito = False
                for evento in eventos:
                    evento_inicio = datetime.fromisoformat(evento['start'].get('dateTime', evento['start'].get('date')).replace('Z', '+00:00'))
                    evento_fim = datetime.fromisoformat(evento['end'].get('dateTime', evento['end'].get('date')).replace('Z', '+00:00'))
                    
                    if (hora_atual < evento_fim and hora_fim_slot > evento_inicio):
                        conflito = True
                        break
                
                if not conflito:
                    horarios_livres.append(hora_atual.strftime("%H:%M"))
                
                # Próximo slot (a cada 30 min)
                hora_atual += timedelta(minutes=30)
            
            return horarios_livres
            
        except Exception as e:
            print(f"❌ Erro ao buscar horários: {e}")
            return self._horarios_padrao(abertura, fechamento)
    
    def _horarios_padrao(self, abertura: str, fechamento: str) -> List[str]:
        """Horários padrão quando não consegue acessar calendário"""
        horarios = []
        hora_inicio = datetime.strptime(abertura, "%H:%M")
        hora_fim = datetime.strptime(fechamento, "%H:%M")
        
        hora_atual = hora_inicio
        while hora_atual < hora_fim:
            horarios.append(hora_atual.strftime("%H:%M"))
            hora_atual += timedelta(minutes=60)  # A cada hora
        
        return horarios
    
    def criar_agendamento(self, 
                         titulo: str,
                         data_hora: str,
                         duracao_minutos: int = 60,
                         cliente_email: str = None,
                         descricao: str = "") -> Dict:
        """Cria agendamento no calendário"""
        
        if self.tipo == "google" and self.service:
            return self._criar_google_event(titulo, data_hora, duracao_minutos, cliente_email, descricao)
        else:
            # Simulação
            return {
                'id': f'sim_{datetime.now().timestamp()}',
                'status': 'confirmado',
                'link': 'https://calendar.google.com/...'
            }
    
    def _criar_google_event(self, titulo: str, data_hora: str, 
                           duracao_minutos: int, cliente_email: str, descricao: str) -> Dict:
        """Cria evento no Google Calendar"""
        try:
            # Converter data/hora
            inicio = datetime.strptime(data_hora, "%Y-%m-%d %H:%M")
            fim = inicio + timedelta(minutes=duracao_minutos)
            
            # Configurar evento
            evento = {
                'summary': titulo,
                'description': descricao,
                'start': {
                    'dateTime': inicio.isoformat(),
                    'timeZone': 'America/Sao_Paulo',
                },
                'end': {
                    'dateTime': fim.isoformat(),
                    'timeZone': 'America/Sao_Paulo',
                },
                'reminders': {
                    'useDefault': False,
                    'overrides': [
                        {'method': 'email', 'minutes': 24 * 60},  # 1 dia antes
                        {'method': 'popup', 'minutes': 30},       # 30 min antes
                    ],
                },
            }
            
            # Adicionar convidado se email fornecido
            if cliente_email:
                evento['attendees'] = [{'email': cliente_email}]
            
            # Criar evento
            evento_criado = self.service.events().insert(
                calendarId='primary', 
                body=evento
            ).execute()
            
            return {
                'id': evento_criado.get('id'),
                'status': 'confirmado',
                'link': evento_criado.get('htmlLink'),
                'google_event': evento_criado
            }
            
        except Exception as e:
            print(f"❌ Erro ao criar evento: {e}")
            return {'id': None, 'status': 'erro', 'erro': str(e)}

# Exemplo de uso integrado com o bot
class BotComCalendario:
    """Bot integrado com calendário"""
    
    def __init__(self, nome_estabelecimento: str, tipo_calendario: str = "google"):
        self.estabelecimento = nome_estabelecimento
        self.calendario = CalendarioManager(tipo_calendario)
    
    def processar_agendamento(self, dados_cliente: Dict) -> str:
        """Processa agendamento com integração ao calendário"""
        
        # Buscar horários disponíveis
        data = dados_cliente.get('data', datetime.now().strftime('%Y-%m-%d'))
        horarios = self.calendario.buscar_horarios_disponiveis(data, data)
        
        if not horarios:
            return "😔 Não temos horários disponíveis para esta data."
        
        # Se cliente especificou horário, verificar disponibilidade
        horario_solicitado = dados_cliente.get('horario')
        if horario_solicitado and horario_solicitado in horarios:
            
            # Criar agendamento no calendário
            titulo = f"Agendamento - {dados_cliente.get('nome', 'Cliente')}"
            data_hora = f"{data} {horario_solicitado}"
            
            resultado = self.calendario.criar_agendamento(
                titulo=titulo,
                data_hora=data_hora,
                cliente_email=dados_cliente.get('email'),
                descricao=f"Cliente: {dados_cliente.get('nome', 'N/A')}\nTelefone: {dados_cliente.get('telefone', 'N/A')}"
            )
            
            if resultado['status'] == 'confirmado':
                return f"""✅ *AGENDAMENTO CONFIRMADO!*

📍 *Local:* {self.estabelecimento}
📅 *Data:* {self._formatar_data(data)}
⏰ *Horário:* {horario_solicitado}
👤 *Cliente:* {dados_cliente.get('nome', 'Cliente')}

📧 *Convite enviado por email!*
🔗 *Link:* {resultado.get('link', 'Verificar calendário')}

⚠️ *Importante:*
• Chegue 5 min antes
• Confirmação por email enviada

Até breve! 😊"""
            else:
                return f"❌ Erro ao criar agendamento: {resultado.get('erro', 'Erro desconhecido')}"
        
        else:
            # Mostrar horários disponíveis
            lista_horarios = ""
            for i, h in enumerate(horarios[:5], 1):  # Máximo 5 opções
                emoji = "🌅" if int(h.split(':')[0]) < 12 else "☀️"
                lista_horarios += f"*{i}.* {emoji} {h}\n"
            
            return f"""📅 *Horários disponíveis para {self._formatar_data(data)}*

{lista_horarios}
💬 *Digite o número* da opção desejada"""
    
    def _formatar_data(self, data_str: str) -> str:
        """Formata data"""
        try:
            data = datetime.strptime(data_str, "%Y-%m-%d")
            dias = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
            return f"{dias[data.weekday()]}, {data.strftime('%d/%m/%Y')}"
        except:
            return data_str

# Teste rápido
if __name__ == "__main__":
    print("📅 TESTE DE INTEGRAÇÃO COM CALENDÁRIO")
    print("=" * 40)
    
    # Criar instância
    calendario = CalendarioManager("google")  # ou "outlook"
    
    # Testar busca de horários
    hoje = datetime.now().strftime('%Y-%m-%d')
    horarios = calendario.buscar_horarios_disponiveis(hoje, hoje)
    
    print(f"📅 Horários disponíveis para hoje:")
    for h in horarios:
        print(f"   ⏰ {h}")
    
    print("\n💡 Para configurar Google Calendar:")
    print("   1. Acesse: https://console.cloud.google.com/")
    print("   2. Crie projeto e habilite Calendar API")
    print("   3. Baixe credentials.json")
    print("   4. Execute este script novamente")
"""
SISTEMA MULTI-EMPRESA - Agendamento para Múltiplas Empresas
"""

import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

@dataclass
class Empresa:
    """Modelo de dados para empresa"""
    id: int
    nome: str
    telefone_whatsapp: str
    email: str
    endereco: str
    horario_abertura: str
    horario_fechamento: str
    servicos: List[str]
    configuracoes: Dict
    ativa: bool = True

@dataclass
class Agendamento:
    """Modelo de dados para agendamento"""
    id: Optional[int]
    empresa_id: int
    cliente_nome: str
    cliente_telefone: str
    cliente_email: Optional[str]
    servico: str
    data_hora: str
    duracao_minutos: int
    status: str
    observacoes: Optional[str]
    criado_em: Optional[str]

class DatabaseManager:
    """Gerenciador do banco de dados"""
    
    def __init__(self, db_path: str = "agendamentos.db"):
        self.db_path = db_path
        self.criar_tabelas()
    
    def criar_tabelas(self):
        """Cria tabelas no banco de dados"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Tabela de empresas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS empresas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                telefone_whatsapp TEXT UNIQUE NOT NULL,
                email TEXT,
                endereco TEXT,
                horario_abertura TEXT DEFAULT '08:00',
                horario_fechamento TEXT DEFAULT '18:00',
                servicos TEXT,  -- JSON array
                configuracoes TEXT,  -- JSON object
                ativa BOOLEAN DEFAULT 1,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Tabela de agendamentos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS agendamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                empresa_id INTEGER,
                cliente_nome TEXT NOT NULL,
                cliente_telefone TEXT NOT NULL,
                cliente_email TEXT,
                servico TEXT NOT NULL,
                data_hora TEXT NOT NULL,
                duracao_minutos INTEGER DEFAULT 60,
                status TEXT DEFAULT 'confirmado',
                observacoes TEXT,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (empresa_id) REFERENCES empresas (id)
            )
        """)
        
        # Tabela de conversas (para contexto)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                empresa_id INTEGER,
                cliente_telefone TEXT,
                estado TEXT,
                contexto TEXT,  -- JSON
                atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (empresa_id) REFERENCES empresas (id),
                UNIQUE(empresa_id, cliente_telefone)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def inserir_empresa(self, empresa: Empresa) -> int:
        """Insere nova empresa"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO empresas 
            (nome, telefone_whatsapp, email, endereco, horario_abertura, 
             horario_fechamento, servicos, configuracoes, ativa)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            empresa.nome,
            empresa.telefone_whatsapp,
            empresa.email,
            empresa.endereco,
            empresa.horario_abertura,
            empresa.horario_fechamento,
            json.dumps(empresa.servicos),
            json.dumps(empresa.configuracoes),
            empresa.ativa
        ))
        
        empresa_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return empresa_id
    
    def buscar_empresa_por_telefone(self, telefone: str) -> Optional[Empresa]:
        """Busca empresa pelo número do WhatsApp"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM empresas WHERE telefone_whatsapp = ? AND ativa = 1
        """, (telefone,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return Empresa(
                id=row[0],
                nome=row[1],
                telefone_whatsapp=row[2],
                email=row[3],
                endereco=row[4],
                horario_abertura=row[5],
                horario_fechamento=row[6],
                servicos=json.loads(row[7]) if row[7] else [],
                configuracoes=json.loads(row[8]) if row[8] else {},
                ativa=bool(row[9])
            )
        return None
    
    def criar_agendamento(self, agendamento: Agendamento) -> int:
        """Cria novo agendamento"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO agendamentos 
            (empresa_id, cliente_nome, cliente_telefone, cliente_email,
             servico, data_hora, duracao_minutos, status, observacoes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            agendamento.empresa_id,
            agendamento.cliente_nome,
            agendamento.cliente_telefone,
            agendamento.cliente_email,
            agendamento.servico,
            agendamento.data_hora,
            agendamento.duracao_minutos,
            agendamento.status,
            agendamento.observacoes
        ))
        
        agendamento_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return agendamento_id
    
    def buscar_agendamentos_empresa(self, empresa_id: int, data: str = None) -> List[Agendamento]:
        """Busca agendamentos de uma empresa"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT * FROM agendamentos WHERE empresa_id = ?"
        params = [empresa_id]
        
        if data:
            query += " AND date(data_hora) = ?"
            params.append(data)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        agendamentos = []
        for row in rows:
            agendamentos.append(Agendamento(
                id=row[0],
                empresa_id=row[1],
                cliente_nome=row[2],
                cliente_telefone=row[3],
                cliente_email=row[4],
                servico=row[5],
                data_hora=row[6],
                duracao_minutos=row[7],
                status=row[8],
                observacoes=row[9],
                criado_em=row[10]
            ))
        
        return agendamentos

class SistemaMultiEmpresa:
    """Sistema principal multi-empresa"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.empresas_cache = {}  # Cache para melhor performance
        self.contexto_conversas = {}  # Contexto das conversas por cliente
    
    def processar_webhook_whatsapp(self, from_number: str, to_number: str, body: str) -> str:
        """
        Processa webhook do WhatsApp
        
        Args:
            from_number: Número do cliente (quem enviou)
            to_number: Número da empresa (quem recebeu)
            body: Conteúdo da mensagem
        """
        
        # Buscar empresa pelo número de destino
        empresa = self._buscar_empresa(to_number)
        if not empresa:
            return "⚠️ Empresa não encontrada ou inativa."
        
        # Verificar se é resposta numérica
        if body.strip().isdigit():
            return self._processar_escolha_numerica(empresa, from_number, int(body.strip()))
        
        # Processar mensagem para esta empresa específica
        return self._processar_mensagem_empresa(empresa, from_number, body)
    
    def _processar_escolha_numerica(self, empresa: Empresa, cliente_telefone: str, escolha: int) -> str:
        """Processa quando cliente escolhe uma opção numérica"""
        
        chave_contexto = f"{empresa.id}_{cliente_telefone}"
        contexto = self.contexto_conversas.get(chave_contexto, {})
        
        if contexto.get('aguardando') == 'escolha_horario':
            horarios = contexto.get('horarios_disponiveis', [])
            
            if 1 <= escolha <= len(horarios):
                horario_escolhido = horarios[escolha - 1]
                servico = contexto.get('servico', empresa.servicos[0])
                data = contexto.get('data', datetime.now().strftime('%Y-%m-%d'))
                
                # Criar agendamento
                agendamento = Agendamento(
                    id=None,
                    empresa_id=empresa.id,
                    cliente_nome="Cliente",
                    cliente_telefone=cliente_telefone,
                    cliente_email=None,
                    servico=servico,
                    data_hora=f"{data} {horario_escolhido}",
                    duracao_minutos=60,
                    status='confirmado',
                    observacoes=None,
                    criado_em=None
                )
                
                agendamento_id = self.db.criar_agendamento(agendamento)
                
                # Limpar contexto
                if chave_contexto in self.contexto_conversas:
                    del self.contexto_conversas[chave_contexto]
                
                return f"""✅ *AGENDAMENTO CONFIRMADO!*

📍 *{empresa.nome}*
📧 *{empresa.email}*
📍 *{empresa.endereco}*

📅 *Data:* {self._formatar_data(data)}
⏰ *Horário:* {horario_escolhido}
🛍️ *Serviço:* {servico}
👤 *Cliente:* {cliente_telefone}

📝 *Código:* #{agendamento_id}

⚠️ *Importante:*
• Chegue 5 min antes
• Para cancelar, envie "cancelar #{agendamento_id}"

Até breve! 😊"""
            
            else:
                horarios = contexto.get('horarios_disponiveis', [])
                return f"❌ Opção inválida! Digite um número entre 1 e {len(horarios)}"
        
        return "🤔 Não entendi. Como posso ajudar?"
    
    def _buscar_empresa(self, telefone: str) -> Optional[Empresa]:
        """Busca empresa com cache"""
        if telefone in self.empresas_cache:
            return self.empresas_cache[telefone]
        
        empresa = self.db.buscar_empresa_por_telefone(telefone)
        if empresa:
            self.empresas_cache[telefone] = empresa
        
        return empresa
    
    def _processar_mensagem_empresa(self, empresa: Empresa, cliente_telefone: str, mensagem: str) -> str:
        """Processa mensagem específica para uma empresa"""
        
        # Detectar intenção (aqui usaria OpenAI em produção)
        intencao = self._detectar_intencao(mensagem, empresa)
        
        if intencao['tipo'] == 'agendar':
            return self._processar_agendamento(empresa, cliente_telefone, intencao)
        elif intencao['tipo'] == 'consultar_horarios':
            return self._mostrar_horarios_disponiveis(empresa, intencao.get('data'))
        elif intencao['tipo'] == 'listar_servicos':
            return self._listar_servicos(empresa)
        else:
            return self._mensagem_boas_vindas(empresa)
    
    def _detectar_intencao(self, mensagem: str, empresa: Empresa) -> Dict:
        """Detecta intenção da mensagem (simplificado)"""
        mensagem_lower = mensagem.lower()
        
        # Verificar se menciona serviços específicos da empresa
        servicos_mencionados = [s for s in empresa.servicos if s.lower() in mensagem_lower]
        
        if any(word in mensagem_lower for word in ['agendar', 'marcar', 'horário']) or servicos_mencionados:
            return {
                'tipo': 'agendar',
                'servico': servicos_mencionados[0] if servicos_mencionados else empresa.servicos[0],
                'data': self._extrair_data(mensagem),
                'horario': self._extrair_horario(mensagem)
            }
        elif any(word in mensagem_lower for word in ['horários', 'disponível', 'quando']):
            return {
                'tipo': 'consultar_horarios',
                'data': self._extrair_data(mensagem)
            }
        elif any(word in mensagem_lower for word in ['serviços', 'o que fazem', 'especialidades']):
            return {
                'tipo': 'listar_servicos'
            }
        else:
            return {'tipo': 'boas_vindas'}
    
    def _extrair_data(self, mensagem: str) -> Optional[str]:
        """Extrai data da mensagem (simplificado)"""
        if 'amanhã' in mensagem.lower():
            return (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        elif 'hoje' in mensagem.lower():
            return datetime.now().strftime('%Y-%m-%d')
        # Adicionar mais lógica de extração de data
        return None
    
    def _extrair_horario(self, mensagem: str) -> Optional[str]:
        """Extrai horário da mensagem (simplificado)"""
        import re
        # Buscar padrões como "14h", "14:00", "2 da tarde"
        patterns = [
            r'(\d{1,2}):(\d{2})',  # 14:30
            r'(\d{1,2})h',         # 14h
            r'(\d{1,2})\s*da\s*(manhã|tarde)',  # 2 da tarde
        ]
        
        for pattern in patterns:
            match = re.search(pattern, mensagem.lower())
            if match:
                if 'tarde' in mensagem.lower() and int(match.group(1)) <= 12:
                    hora = int(match.group(1)) + 12
                else:
                    hora = int(match.group(1))
                
                minuto = int(match.group(2)) if len(match.groups()) > 1 and match.group(2) else 0
                return f"{hora:02d}:{minuto:02d}"
        
        return None
    
    def _processar_agendamento(self, empresa: Empresa, cliente_telefone: str, dados: Dict) -> str:
        """Processa solicitação de agendamento"""
        
        # Só cria agendamento se tiver data E horário específicos
        if dados.get('data') and dados.get('horario'):
            # Criar agendamento imediatamente
            agendamento = Agendamento(
                id=None,
                empresa_id=empresa.id,
                cliente_nome="Cliente",
                cliente_telefone=cliente_telefone,
                cliente_email=None,
                servico=dados['servico'],
                data_hora=f"{dados['data']} {dados['horario']}",
                duracao_minutos=60,
                status='confirmado',
                observacoes=None,
                criado_em=None
            )
            
            agendamento_id = self.db.criar_agendamento(agendamento)
            
            return f"""✅ *AGENDAMENTO CONFIRMADO!*

📍 *{empresa.nome}*
📧 *{empresa.email}*
📍 *{empresa.endereco}*

📅 *Data:* {self._formatar_data(dados['data'])}
⏰ *Horário:* {dados['horario']}
🛍️ *Serviço:* {dados['servico']}
👤 *Cliente:* {cliente_telefone}

📝 *Código:* #{agendamento_id}

⚠️ *Importante:*
• Chegue 5 min antes
• Para cancelar, envie "cancelar #{agendamento_id}"

Até breve! 😊"""
        
        else:
            # Falta informação - mostrar opções para escolha
            return self._mostrar_horarios_para_escolha(empresa, cliente_telefone, dados)
    
    def _mostrar_horarios_para_escolha(self, empresa: Empresa, cliente_telefone: str, dados: Dict) -> str:
        """Mostra horários para o cliente escolher por número"""
        
        data = dados.get('data') or datetime.now().strftime('%Y-%m-%d')
        servico = dados.get('servico', empresa.servicos[0])
        
        # Buscar agendamentos existentes
        agendamentos = self.db.buscar_agendamentos_empresa(empresa.id, data)
        horarios_ocupados = [ag.data_hora.split()[1] for ag in agendamentos]
        
        # Gerar horários disponíveis
        horarios_disponiveis = []
        hora_atual = datetime.strptime(empresa.horario_abertura, '%H:%M')
        hora_fechamento = datetime.strptime(empresa.horario_fechamento, '%H:%M')
        
        while hora_atual < hora_fechamento:
            horario_str = hora_atual.strftime('%H:%M')
            if horario_str not in horarios_ocupados:
                horarios_disponiveis.append(horario_str)
            hora_atual += timedelta(hours=1)
        
        if horarios_disponiveis:
            # Salvar contexto da conversa
            chave_contexto = f"{empresa.id}_{cliente_telefone}"
            self.contexto_conversas[chave_contexto] = {
                'aguardando': 'escolha_horario',
                'horarios_disponiveis': horarios_disponiveis,
                'servico': servico,
                'data': data
            }
            
            lista = ""
            for i, h in enumerate(horarios_disponiveis[:6], 1):  # Máx 6 opções
                emoji = "🌅" if int(h.split(':')[0]) < 12 else "☀️"
                lista += f"*{i}.* {emoji} {h}\n"
            
            return f"""📅 *Horários disponíveis - {self._formatar_data(data)}*
*{empresa.nome}*
🛍️ *Serviço:* {servico}

{lista}
💬 *Digite o NÚMERO* da opção desejada (1 a {len(horarios_disponiveis[:6])})

Ou digite:
• *"Amanhã"* para ver outro dia
• *"Serviços"* para ver nossa lista"""
        
        else:
            return f"""😔 *Sem horários disponíveis para {self._formatar_data(data)}*

*{empresa.nome}*

🗓️ Tente:
• *"Amanhã"* - Ver próximo dia
• *"Serviços"* - Nossos serviços

📞 Urgente? Ligue: {empresa.telefone_whatsapp}"""
    
    def _mostrar_horarios_disponiveis(self, empresa: Empresa, data: str = None) -> str:
        """Mostra horários disponíveis da empresa"""
        
        if not data:
            data = datetime.now().strftime('%Y-%m-%d')
        
        # Buscar agendamentos existentes
        agendamentos = self.db.buscar_agendamentos_empresa(empresa.id, data)
        horarios_ocupados = [ag.data_hora.split()[1] for ag in agendamentos]
        
        # Gerar horários disponíveis
        horarios_disponiveis = []
        hora_atual = datetime.strptime(empresa.horario_abertura, '%H:%M')
        hora_fechamento = datetime.strptime(empresa.horario_fechamento, '%H:%M')
        
        while hora_atual < hora_fechamento:
            horario_str = hora_atual.strftime('%H:%M')
            if horario_str not in horarios_ocupados:
                horarios_disponiveis.append(horario_str)
            hora_atual += timedelta(hours=1)
        
        if horarios_disponiveis:
            lista = ""
            for i, h in enumerate(horarios_disponiveis[:6], 1):  # Máx 6 opções
                emoji = "🌅" if int(h.split(':')[0]) < 12 else "☀️"
                lista += f"*{i}.* {emoji} {h}\n"
            
            return f"""📅 *Horários disponíveis - {self._formatar_data(data)}*
*{empresa.nome}*

{lista}
💬 *Digite:*
• *Número* da opção desejada
• *"Amanhã"* para ver outro dia
• *"Serviços"* para ver nossa lista"""
        
        else:
            return f"""😔 *Sem horários disponíveis para {self._formatar_data(data)}*

*{empresa.nome}*

🗓️ Tente:
• *"Amanhã"* - Ver próximo dia
• *"Serviços"* - Nossos serviços

📞 Urgente? Ligue: {empresa.telefone_whatsapp}"""
    
    def _listar_servicos(self, empresa: Empresa) -> str:
        """Lista serviços da empresa"""
        lista_servicos = ""
        for i, servico in enumerate(empresa.servicos, 1):
            lista_servicos += f"*{i}.* {servico}\n"
        
        return f"""🛍️ *Nossos Serviços*
*{empresa.nome}*

{lista_servicos}
💬 *Para agendar:*
Digite: *"Quero agendar [serviço]"*
Exemplo: *"Quero agendar corte"*

📞 *Contato:* {empresa.telefone_whatsapp}"""
    
    def _mensagem_boas_vindas(self, empresa: Empresa) -> str:
        """Mensagem personalizada de boas-vindas"""
        servicos_resumo = ", ".join(empresa.servicos[:3])
        if len(empresa.servicos) > 3:
            servicos_resumo += "..."
        
        return f"""👋 *Olá! Bem-vindo ao {empresa.nome}!*

🤖 Eu sou sua assistente virtual 24h

🛍️ *Oferecemos:* {servicos_resumo}

💬 *Como posso ajudar?*
✅ *"Quero agendar"* - Marcar horário
📅 *"Horários disponíveis"* - Ver agenda
🛍️ *"Serviços"* - Nossa lista completa

📍 *{empresa.endereco}*
📧 *{empresa.email}*

Ou me conta o que precisa! 😊"""
    
    def _formatar_data(self, data_str: str) -> str:
        """Formata data"""
        try:
            data = datetime.strptime(data_str, "%Y-%m-%d")
            dias = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
            return f"{dias[data.weekday()]}, {data.strftime('%d/%m/%Y')}"
        except:
            return data_str
    
    def cadastrar_empresa(self, dados_empresa: Dict) -> int:
        """Cadastra nova empresa no sistema"""
        empresa = Empresa(
            id=0,  # Será gerado pelo banco
            nome=dados_empresa['nome'],
            telefone_whatsapp=dados_empresa['telefone'],
            email=dados_empresa.get('email', ''),
            endereco=dados_empresa.get('endereco', ''),
            horario_abertura=dados_empresa.get('horario_abertura', '08:00'),
            horario_fechamento=dados_empresa.get('horario_fechamento', '18:00'),
            servicos=dados_empresa.get('servicos', ['Atendimento Geral']),
            configuracoes=dados_empresa.get('configuracoes', {})
        )
        
        return self.db.inserir_empresa(empresa)

# Exemplo de uso
def exemplo_uso():
    """Exemplo de como usar o sistema multi-empresa"""
    
    print("🏢 SISTEMA MULTI-EMPRESA - EXEMPLO DE USO")
    print("=" * 50)
    
    # Inicializar sistema
    sistema = SistemaMultiEmpresa()
    
    # Cadastrar algumas empresas de exemplo
    empresas_exemplo = [
        {
            'nome': 'Salão Beleza Total',
            'telefone': '+5511999999001',
            'email': 'contato@belezatotal.com',
            'endereco': 'Rua das Flores, 123',
            'servicos': ['Corte', 'Escova', 'Coloração', 'Manicure']
        },
        {
            'nome': 'Clínica Dr. Silva',
            'telefone': '+5511999999002', 
            'email': 'agenda@clinicasilva.com',
            'endereco': 'Av. Saúde, 456',
            'horario_abertura': '07:00',
            'horario_fechamento': '19:00',
            'servicos': ['Consulta Geral', 'Cardiologia', 'Exames']
        },
        {
            'nome': 'Pet Shop Amigo Fiel',
            'telefone': '+5511999999003',
            'email': 'banho@amigofiel.com', 
            'endereco': 'Rua dos Pets, 789',
            'servicos': ['Banho', 'Tosa', 'Consulta Veterinária']
        }
    ]
    
    for empresa_dados in empresas_exemplo:
        try:
            empresa_id = sistema.cadastrar_empresa(empresa_dados)
            print(f"✅ {empresa_dados['nome']} cadastrada (ID: {empresa_id})")
        except Exception as e:
            print(f"❌ Erro ao cadastrar {empresa_dados['nome']}: {e}")
    
    print("\n📱 SIMULAÇÃO DE MENSAGENS:")
    print("-" * 30)
    
    # Simular algumas mensagens
    simulacoes = [
        ('+5511888888888', '+5511999999001', 'Oi, quero agendar um corte'),
        ('+5511777777777', '+5511999999002', 'Preciso de consulta médica'),
        ('+5511666666666', '+5511999999003', 'Meu cachorro precisa de banho'),
        ('+5511555555555', '+5511999999001', 'Que horários vocês têm?'),
    ]
    
    for from_num, to_num, mensagem in simulacoes:
        print(f"\n📱 {from_num} → {to_num}: {mensagem}")
        resposta = sistema.processar_webhook_whatsapp(from_num, to_num, mensagem)
        print(f"🤖 Resposta:\n{resposta}")
        print("-" * 50)

if __name__ == "__main__":
    exemplo_uso()
"""
TESTE SIMPLES DO CHAT BOT CORRIGIDO
"""

from chat_bot import ChatBot

def testar_chat():
    print("🧪 TESTANDO CHAT BOT CORRIGIDO")
    print("=" * 40)
    
    bot = ChatBot("Salão Teste")
    
    cenarios = [
        ("Oi", "Deve mostrar boas-vindas"),
        ("Quero agendar", "Deve mostrar horários para escolha"),
        ("1", "Deve confirmar agendamento para primeiro horário"),
        ("Horários disponíveis", "Deve mostrar lista de horários"),
        ("Quero agendar amanhã às 15:30", "Deve confirmar agendamento específico"),
    ]
    
    for mensagem, esperado in cenarios:
        print(f"\n📱 Cliente: {mensagem}")
        print(f"💭 Esperado: {esperado}")
        
        resposta = bot.processar_mensagem(mensagem)
        print(f"🤖 Bot responde:")
        print(resposta)
        print("-" * 40)

if __name__ == "__main__":
    testar_chat()
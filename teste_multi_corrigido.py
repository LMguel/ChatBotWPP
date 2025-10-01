"""
TESTE DO SISTEMA MULTI-EMPRESA CORRIGIDO
"""

from sistema_multi_empresa import SistemaMultiEmpresa

def testar_sistema_multi():
    print("🧪 TESTANDO SISTEMA MULTI-EMPRESA CORRIGIDO")
    print("=" * 50)
    
    sistema = SistemaMultiEmpresa()
    
    # Cadastrar empresa de teste (se não existir)
    try:
        sistema.cadastrar_empresa({
            'nome': 'Salão Teste',
            'telefone': '+5511999999999',
            'email': 'teste@salao.com',
            'servicos': ['Corte', 'Escova']
        })
        print("✅ Empresa cadastrada: Salão Teste (+5511999999999)")
    except Exception:
        print("✅ Empresa já existe: Salão Teste (+5511999999999)")
    print()
    
    cenarios = [
        ("Oi", "Deve mostrar boas-vindas"),
        ("Quero agendar", "Deve mostrar horários para escolha"),
        ("1", "Deve confirmar agendamento para primeiro horário"),
        ("Que horários vocês têm?", "Deve mostrar lista de horários"),
    ]
    
    cliente = "+5511888888888"
    empresa_tel = "+5511999999999"
    
    for mensagem, esperado in cenarios:
        print(f"📱 Cliente {cliente}: {mensagem}")
        print(f"💭 Esperado: {esperado}")
        
        resposta = sistema.processar_webhook_whatsapp(cliente, empresa_tel, mensagem)
        print(f"🤖 Bot responde:")
        print(resposta)
        print("-" * 50)

if __name__ == "__main__":
    testar_sistema_multi()
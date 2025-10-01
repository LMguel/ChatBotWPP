"""
🤖 SISTEMA DE AGENDAMENTO VIA WHATSAPP - MENU PRINCIPAL
Execute: python main.py
"""

import sys
import os

def mostrar_menu():
    """Mostra menu principal do sistema"""
    
    print("🤖 SISTEMA DE AGENDAMENTO VIA WHATSAPP")
    print("=" * 50)
    print("📅 Sistema completo para múltiplas empresas")
    print("💬 Chat bot com IA integrada")
    print("🗓️ Integração com calendários")
    print("=" * 50)
    print()
    
    opcoes = [
        ("1", "💬 Chat Bot Simples", "chat_bot.py", "Teste interativo com um estabelecimento"),
        ("2", "🏢 Sistema Multi-Empresa", "sistema_multi_empresa.py", "Demonstração completa com múltiplas empresas"),
        ("3", "🧪 Teste Chat Bot", "teste_chat_corrigido.py", "Teste automatizado do chat"),
        ("4", "🧪 Teste Multi-Empresa", "teste_multi_corrigido.py", "Teste automatizado do sistema completo"),
        ("5", "📅 Integração Calendário", "calendario_integration.py", "Teste integração com Google Calendar"),
        ("6", "📖 Abrir Guia Completo", "GUIA_COMPLETO.md", "Documentação completa do sistema"),
        ("0", "🚪 Sair", None, "Encerrar programa")
    ]
    
    print("🎯 ESCOLHA UMA OPÇÃO:")
    for codigo, titulo, arquivo, descricao in opcoes:
        print(f"   {codigo}. {titulo}")
        print(f"      {descricao}")
        print()
    
    return opcoes

def executar_opcao(opcao, opcoes):
    """Executa a opção escolhida"""
    
    for codigo, titulo, arquivo, descricao in opcoes:
        if opcao == codigo:
            if codigo == "0":
                print("👋 Sistema encerrado. Obrigado!")
                return False
            
            elif codigo == "6":
                # Abrir guia no bloco de notas
                try:
                    os.system(f"notepad {arquivo}")
                except:
                    print(f"📖 Abra o arquivo: {arquivo}")
                return True
            
            elif arquivo:
                print(f"\n🚀 Executando: {titulo}")
                print("=" * 50)
                
                try:
                    os.system(f"python {arquivo}")
                except KeyboardInterrupt:
                    print("\n⚠️ Execução interrompida pelo usuário")
                except Exception as e:
                    print(f"❌ Erro ao executar: {e}")
                
                print("\n" + "=" * 50)
                input("⏎ Pressione ENTER para voltar ao menu...")
                return True
    
    print("❌ Opção inválida! Tente novamente.")
    return True

def verificar_arquivos():
    """Verifica se todos os arquivos necessários existem"""
    
    arquivos_essenciais = [
        "chat_bot.py",
        "sistema_multi_empresa.py", 
        "calendario_integration.py",
        "mvp_melhorado_producao.py",
        "requirements.txt"
    ]
    
    arquivos_faltando = []
    for arquivo in arquivos_essenciais:
        if not os.path.exists(arquivo):
            arquivos_faltando.append(arquivo)
    
    if arquivos_faltando:
        print("⚠️ ARQUIVOS FALTANDO:")
        for arquivo in arquivos_faltando:
            print(f"   ❌ {arquivo}")
        print("\n💡 Certifique-se de que todos os arquivos estão no diretório atual.")
        return False
    
    return True

def mostrar_status_sistema():
    """Mostra status atual do sistema"""
    
    print("📊 STATUS DO SISTEMA:")
    print("-" * 30)
    
    # Verificar banco de dados
    if os.path.exists("agendamentos.db"):
        print("   ✅ Banco de dados: Ativo")
    else:
        print("   ⚠️ Banco de dados: Será criado automaticamente")
    
    # Verificar logs
    if os.path.exists("agendamentos.log"):
        print("   ✅ Sistema de logs: Ativo")
    else:
        print("   ⚠️ Sistema de logs: Será criado automaticamente")
    
    # Verificar dependências
    try:
        import sqlite3
        print("   ✅ SQLite: Disponível")
    except:
        print("   ❌ SQLite: Não disponível")
    
    print()

def main():
    """Função principal"""
    
    # Verificar arquivos
    if not verificar_arquivos():
        input("⏎ Pressione ENTER para sair...")
        return
    
    # Loop principal
    while True:
        # Limpar tela (funciona no Windows e Linux)
        os.system('cls' if os.name == 'nt' else 'clear')
        
        # Mostrar status
        mostrar_status_sistema()
        
        # Mostrar menu
        opcoes = mostrar_menu()
        
        # Obter escolha do usuário
        try:
            escolha = input("👉 Digite sua opção: ").strip()
            
            # Executar opção
            if not executar_opcao(escolha, opcoes):
                break
                
        except KeyboardInterrupt:
            print("\n👋 Sistema encerrado pelo usuário.")
            break
        except Exception as e:
            print(f"❌ Erro inesperado: {e}")
            input("⏎ Pressione ENTER para continuar...")

if __name__ == "__main__":
    main()
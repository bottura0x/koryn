#!/usr/bin/env python3
"""
Koryn - Interface CLI Interativa
Interface amigável para transcrição de vídeos do YouTube
"""

import os
import sys
from pathlib import Path
from typing import List
import datetime

from main import YouTubeTranscriber
import inquirer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.text import Text
from rich import print as rprint
from dotenv import load_dotenv

# Console global para rich
console = Console()

class KorynInteractiveApp:
    """Aplicação CLI interativa do Koryn"""
    
    def __init__(self):
        self.transcriber = None
        self.config = {
            'verbose': False,
            'auto_model': True,
            'chunk_duration': 600  # 10 minutos
        }
    
    def show_banner(self):
        """Mostra banner inicial"""
        banner = Panel.fit(
            "[bold blue]🎬 Koryn - Transcritor de Vídeos do YouTube[/bold blue]\n"
            "[dim]Transforme qualquer vídeo do YouTube em transcrição markdown[/dim]",
            style="blue"
        )
        console.print(banner)
        console.print()
    
    def check_setup(self):
        """Verifica se o setup está correto"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            console.print(Panel(
                "[red]❌ Chave da API OpenAI não encontrada![/red]\n\n"
                "Para configurar:\n"
                "1. Copie o arquivo de exemplo: [cyan]cp .env.example .env[/cyan]\n"
                "2. Edite o arquivo .env e adicione sua chave da OpenAI\n"
                "3. Obtenha sua chave em: [link]https://platform.openai.com/api-keys[/link]",
                title="⚙️ Configuração Necessária",
                style="red"
            ))
            return False
        
        try:
            self.transcriber = YouTubeTranscriber()
            console.print("✅ [green]Setup verificado com sucesso![/green]")
            return True
        except Exception as e:
            console.print(f"❌ [red]Erro na verificação: {e}[/red]")
            return False
    
    def show_main_menu(self):
        """Mostra menu principal"""
        choices = [
            "🎬 Transcrever novo vídeo",
            "📁 Ver transcrições existentes", 
            "⚙️ Configurações",
            "ℹ️ Sobre o Koryn",
            "🚪 Sair"
        ]
        
        questions = [
            inquirer.List('action',
                message="O que você gostaria de fazer?",
                choices=choices,
                carousel=True
            ),
        ]
        
        answers = inquirer.prompt(questions)
        return answers['action'] if answers else None
    
    def transcribe_video(self):
        """Interface para transcrever vídeo"""
        console.print("\n[bold blue]🎬 Transcrição de Vídeo[/bold blue]")
        
        # Pedir URL
        questions = [
            inquirer.Text('url',
                message="Cole a URL do vídeo do YouTube",
                validate=lambda _, x: self.validate_youtube_url(x)
            ),
        ]
        
        answers = inquirer.prompt(questions)
        if not answers:
            return
        
        url = answers['url']
        
        # Confirmar processamento
        console.print(f"\n📹 URL: [cyan]{url}[/cyan]")
        
        confirm = inquirer.confirm("Deseja iniciar a transcrição?", default=True)
        if not confirm:
            return
        
        # Processar vídeo
        try:
            console.print("\n[yellow]🚀 Iniciando processamento...[/yellow]")
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                
                task = progress.add_task("Processando vídeo...", total=None)
                saved_path = self.transcriber.process_video(url, verbose=self.config['verbose'])
                progress.update(task, description="Concluído!")
            
            # Mostrar resultado
            self.show_success_result(saved_path)
            
        except Exception as e:
            console.print(f"\n❌ [red]Erro: {e}[/red]")
            input("\nPressione Enter para continuar...")
    
    def validate_youtube_url(self, url):
        """Valida URL do YouTube"""
        if not url:
            return False
        return "youtube.com" in url or "youtu.be" in url
    
    def show_success_result(self, saved_path):
        """Mostra resultado de sucesso"""
        # Ler informações do arquivo
        try:
            with open(saved_path, 'r', encoding='utf-8') as f:
                content = f.read()
                word_count = len(content.split())
                char_count = len(content)
            
            file_size = os.path.getsize(saved_path) / 1024  # KB
            
            result_panel = Panel(
                f"[green]✅ Transcrição concluída com sucesso![/green]\n\n"
                f"📄 Arquivo: [cyan]{saved_path}[/cyan]\n"
                f"📊 Estatísticas:\n"
                f"   • Palavras: {word_count:,}\n"
                f"   • Caracteres: {char_count:,}\n"
                f"   • Tamanho do arquivo: {file_size:.1f} KB",
                title="🎉 Sucesso!",
                style="green"
            )
            console.print(result_panel)
            
        except Exception:
            console.print(f"✅ [green]Transcrição salva em: {saved_path}[/green]")
        
        input("\nPressione Enter para continuar...")
    
    def show_existing_transcripts(self):
        """Mostra transcrições existentes"""
        console.print("\n[bold blue]📁 Transcrições Existentes[/bold blue]")
        
        transcripts_dir = Path("transcricoes")
        if not transcripts_dir.exists():
            console.print("📂 [yellow]Nenhuma transcrição encontrada ainda.[/yellow]")
            input("\nPressione Enter para continuar...")
            return
        
        md_files = list(transcripts_dir.glob("*.md"))
        
        if not md_files:
            console.print("📂 [yellow]Nenhuma transcrição encontrada ainda.[/yellow]")
            input("\nPressione Enter para continuar...")
            return
        
        # Criar tabela
        table = Table(title="Suas Transcrições")
        table.add_column("📄 Arquivo", style="cyan")
        table.add_column("📅 Modificado", style="green")
        table.add_column("📊 Tamanho", justify="right", style="magenta")
        
        for file_path in sorted(md_files, key=lambda x: x.stat().st_mtime, reverse=True):
            mod_time = datetime.datetime.fromtimestamp(file_path.stat().st_mtime)
            size_kb = file_path.stat().st_size / 1024
            
            table.add_row(
                file_path.name,
                mod_time.strftime("%d/%m/%Y %H:%M"),
                f"{size_kb:.1f} KB"
            )
        
        console.print(table)
        
        # Opções
        choices = ["📖 Abrir uma transcrição", "🗑️ Deletar uma transcrição", "⬅️ Voltar"]
        action = inquirer.list_input("O que fazer?", choices=choices)
        
        if action == "📖 Abrir uma transcrição":
            self.open_transcript(md_files)
        elif action == "🗑️ Deletar uma transcrição":
            self.delete_transcript(md_files)
    
    def open_transcript(self, files):
        """Abre uma transcrição"""
        file_choices = [f.name for f in files] + ["⬅️ Voltar"]
        
        selected = inquirer.list_input(
            "Qual transcrição abrir?", 
            choices=file_choices
        )
        
        if selected == "⬅️ Voltar":
            return
        
        file_path = Path("transcricoes") / selected
        
        try:
            # Abrir no editor padrão do sistema
            if sys.platform == "darwin":  # macOS
                os.system(f"open '{file_path}'")
            elif sys.platform == "linux":
                os.system(f"xdg-open '{file_path}'")
            elif sys.platform == "win32":
                os.system(f"start '{file_path}'")
            
            console.print(f"📖 [green]Abrindo {selected}...[/green]")
            
        except Exception as e:
            console.print(f"❌ [red]Erro ao abrir arquivo: {e}[/red]")
        
        input("\nPressione Enter para continuar...")
    
    def delete_transcript(self, files):
        """Deleta uma transcrição"""
        file_choices = [f.name for f in files] + ["⬅️ Voltar"]
        
        selected = inquirer.list_input(
            "Qual transcrição deletar?", 
            choices=file_choices
        )
        
        if selected == "⬅️ Voltar":
            return
        
        # Confirmar
        confirm = inquirer.confirm(f"Tem certeza que deseja deletar '{selected}'?", default=False)
        
        if confirm:
            file_path = Path("transcricoes") / selected
            try:
                file_path.unlink()
                console.print(f"🗑️ [green]'{selected}' deletado com sucesso![/green]")
            except Exception as e:
                console.print(f"❌ [red]Erro ao deletar: {e}[/red]")
        else:
            console.print("❌ [yellow]Operação cancelada.[/yellow]")
        
        input("\nPressione Enter para continuar...")
    
    def show_settings(self):
        """Mostra configurações"""
        console.print("\n[bold blue]⚙️ Configurações[/bold blue]")
        
        choices = [
            f"🔍 Modo verboso: {'✅ Ativado' if self.config['verbose'] else '❌ Desativado'}",
            f"🤖 Seleção automática de modelo: {'✅ Ativado' if self.config['auto_model'] else '❌ Desativado'}",
            f"⏱️ Duração dos chunks: {self.config['chunk_duration']//60} minutos",
            "🔑 Configurar chave da API OpenAI",
            "⬅️ Voltar"
        ]
        
        action = inquirer.list_input("Configurações:", choices=choices)
        
        if "Modo verboso" in action:
            self.config['verbose'] = not self.config['verbose']
            console.print(f"🔍 Modo verboso: {'✅ Ativado' if self.config['verbose'] else '❌ Desativado'}")
        
        elif "Seleção automática" in action:
            self.config['auto_model'] = not self.config['auto_model']
            console.print(f"🤖 Seleção automática: {'✅ Ativado' if self.config['auto_model'] else '❌ Desativado'}")
        
        elif "Duração dos chunks" in action:
            minutes = inquirer.text("Duração dos chunks (em minutos):", default=str(self.config['chunk_duration']//60))
            try:
                self.config['chunk_duration'] = int(minutes) * 60
                console.print(f"⏱️ Duração atualizada para {minutes} minutos")
            except:
                console.print("❌ [red]Valor inválido[/red]")
        
        elif "Configurar chave" in action:
            self.configure_api_key()
        
        if action != "⬅️ Voltar":
            input("\nPressione Enter para continuar...")
    
    def configure_api_key(self):
        """Configura chave da API"""
        console.print("\n[yellow]🔑 Configuração da Chave da API OpenAI[/yellow]")
        
        current_key = os.getenv("OPENAI_API_KEY")
        if current_key:
            masked_key = current_key[:8] + "..." + current_key[-4:] if len(current_key) > 12 else "***"
            console.print(f"Chave atual: {masked_key}")
        
        new_key = inquirer.text("Nova chave da API (deixe vazio para cancelar):", default="")
        
        if new_key.strip():
            try:
                # Atualizar arquivo .env
                env_path = Path(".env")
                
                if env_path.exists():
                    with open(env_path, 'r') as f:
                        content = f.read()
                    
                    if "OPENAI_API_KEY" in content:
                        # Substituir linha existente
                        lines = content.split('\n')
                        for i, line in enumerate(lines):
                            if line.startswith('OPENAI_API_KEY'):
                                lines[i] = f"OPENAI_API_KEY={new_key}"
                                break
                        content = '\n'.join(lines)
                    else:
                        # Adicionar nova linha
                        content += f"\nOPENAI_API_KEY={new_key}"
                else:
                    # Criar novo arquivo
                    content = f"OPENAI_API_KEY={new_key}"
                
                with open(env_path, 'w') as f:
                    f.write(content)
                
                # Recarregar variáveis
                load_dotenv(override=True)
                
                console.print("✅ [green]Chave da API atualizada com sucesso![/green]")
                
                # Reinicializar transcriber
                try:
                    self.transcriber = YouTubeTranscriber()
                    console.print("✅ [green]Cliente OpenAI reinicializado![/green]")
                except Exception as e:
                    console.print(f"❌ [red]Erro ao testar nova chave: {e}[/red]")
                
            except Exception as e:
                console.print(f"❌ [red]Erro ao salvar configuração: {e}[/red]")
        else:
            console.print("❌ [yellow]Operação cancelada.[/yellow]")
    
    def show_about(self):
        """Mostra informações sobre o app"""
        about_text = """
[bold blue]🎬 Koryn - Transcritor de Vídeos do YouTube[/bold blue]

[dim]Versão: 1.0.0[/dim]

[yellow]Funcionalidades:[/yellow]
• 📥 Download automático de áudio do YouTube
• 🎧 Transcrição usando modelos OpenAI avançados
• 📝 Salvamento em formato Markdown
• ⚡ Divisão automática para vídeos longos
• 🛡️ Seleção inteligente de modelo baseada no tamanho

[yellow]Modelos suportados:[/yellow]
• gpt-4o-transcribe (alta qualidade)
• whisper-1 (confiável para arquivos grandes)

[yellow]Desenvolvido com:[/yellow]
• Python 3.11+
• OpenAI API
• yt-dlp
• Rich & Inquirer

[cyan]💡 Dicas:[/cyan]
• Vídeos > 10 min são automaticamente divididos
• Arquivos > 15MB usam whisper-1 para maior confiabilidade
• Use modo verboso para ver estatísticas detalhadas
        """
        
        console.print(Panel(about_text, title="ℹ️ Sobre o Koryn", style="blue"))
        input("\nPressione Enter para continuar...")
    
    def run(self):
        """Loop principal da aplicação"""
        # Banner inicial
        self.show_banner()
        
        # Verificar setup
        if not self.check_setup():
            console.print("\n[red]Configure o aplicativo antes de continuar.[/red]")
            return
        
        # Loop principal
        while True:
            try:
                console.print()
                action = self.show_main_menu()
                
                if not action or action == "🚪 Sair":
                    console.print("\n👋 [blue]Obrigado por usar o Koryn![/blue]")
                    break
                
                elif action == "🎬 Transcrever novo vídeo":
                    self.transcribe_video()
                
                elif action == "📁 Ver transcrições existentes":
                    self.show_existing_transcripts()
                
                elif action == "⚙️ Configurações":
                    self.show_settings()
                
                elif action == "ℹ️ Sobre o Koryn":
                    self.show_about()
                
            except KeyboardInterrupt:
                console.print("\n\n👋 [blue]Saindo... Até logo![/blue]")
                break
            except Exception as e:
                console.print(f"\n❌ [red]Erro inesperado: {e}[/red]")
                input("Pressione Enter para continuar...")

def main():
    """Função principal"""
    load_dotenv()
    app = KorynInteractiveApp()
    app.run()

if __name__ == "__main__":
    main()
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
import glob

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
            "🎵 Transcrever pasta (MP4/MP3)",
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
    
    def batch_transcribe_folder(self):
        """Interface para transcrição em lote de arquivos MP4 e MP3"""
        console.print("\n[bold blue]🎵 Transcrição em Lote de Arquivos de Áudio[/bold blue]")
        console.print("[dim]Transcreva todos os arquivos MP4 e MP3 de uma pasta[/dim]\n")
        
        console.print("[yellow]💡 Exemplos de caminhos:[/yellow]")
        console.print("   • [cyan]~/Downloads/[/cyan] (pasta Downloads)")
        console.print("   • [cyan]./videos/[/cyan] (pasta videos na pasta atual)")
        console.print("   • [cyan]/Users/seu_usuario/Videos/[/cyan] (caminho completo)")
        console.print()
        
        # Pedir caminho da pasta com validação manual
        while True:
            questions = [
                inquirer.Text('folder_path',
                    message="Digite o caminho da pasta com os arquivos MP4/MP3",
                ),
            ]
            
            answers = inquirer.prompt(questions)
            if not answers:
                return
            
            path_input = answers['folder_path'].strip()
            
            # Validar caminho
            if not path_input:
                console.print("❌ [red]Por favor, digite um caminho válido.[/red]\n")
                continue
            
            folder_path = Path(path_input).expanduser().resolve()
            
            if not folder_path.exists():
                console.print(f"❌ [red]Pasta não existe: {folder_path}[/red]\n")
                retry = inquirer.confirm("Tentar novamente?", default=True)
                if not retry:
                    return
                continue
            
            if not folder_path.is_dir():
                console.print(f"❌ [red]Caminho não é uma pasta: {folder_path}[/red]\n")
                retry = inquirer.confirm("Tentar novamente?", default=True)
                if not retry:
                    return
                continue
                
            # Caminho válido, sair do loop
            break
        
        # Encontrar arquivos MP4 e MP3
        audio_files = (
            list(folder_path.glob("*.mp4")) + list(folder_path.glob("*.MP4")) +
            list(folder_path.glob("*.mp3")) + list(folder_path.glob("*.MP3"))
        )
        
        if not audio_files:
            console.print(f"📁 [yellow]Nenhum arquivo MP4 ou MP3 encontrado em: {folder_path}[/yellow]")
            input("\nPressione Enter para continuar...")
            return
        
        console.print(f"📁 Pasta: [cyan]{folder_path}[/cyan]")
        console.print(f"🎵 Encontrados {len(audio_files)} arquivos de áudio:")
        
        # Mostrar lista de arquivos
        for i, file_path in enumerate(audio_files, 1):
            file_size = file_path.stat().st_size / (1024 * 1024)  # MB
            file_type = "🎬 MP4" if file_path.suffix.lower() == '.mp4' else "🎧 MP3"
            console.print(f"  {i}. {file_path.name} ({file_size:.1f} MB) - {file_type}")
        
        # Confirmar processamento
        console.print()
        confirm = inquirer.confirm(f"Deseja transcrever todos os {len(audio_files)} arquivos?", default=True)
        if not confirm:
            return
        
        # Escolher formato de transcrição
        console.print("\n[bold blue]📝 Formato de Transcrição[/bold blue]")
        format_choices = [
            "📄 Padrão (um arquivo por transcrição)",
            "📋 Concatenado (um arquivo único com todas as transcrições)"
        ]
        
        format_question = [
            inquirer.List('format',
                message="Escolha o formato de saída:",
                choices=format_choices,
                carousel=True
            ),
        ]
        
        format_answer = inquirer.prompt(format_question)
        if not format_answer:
            return
        
        is_concatenated = "Concatenado" in format_answer['format']
        
        # Criar pasta transcriptions
        transcriptions_folder = folder_path / "transcriptions"
        transcriptions_folder.mkdir(exist_ok=True)
        console.print(f"📁 Pasta de transcrições: [cyan]{transcriptions_folder}[/cyan]")
        
        # Processar arquivos
        successful = 0
        failed = 0
        all_transcripts = []  # Para formato concatenado
        
        try:
            console.print("\n[yellow]🚀 Iniciando processamento em lote...[/yellow]")
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                
                main_task = progress.add_task(f"Processando {len(audio_files)} arquivos...", total=len(audio_files))
                
                for i, audio_file in enumerate(audio_files, 1):
                    current_task = progress.add_task(f"Arquivo {i}/{len(audio_files)}: {audio_file.name}", total=None)
                    
                    try:
                        if is_concatenated:
                            # Para formato concatenado, coletar transcrições
                            transcript_data = self.process_local_audio_for_concatenation(audio_file, progress, current_task)
                            if transcript_data:
                                all_transcripts.append(transcript_data)
                                successful += 1
                                progress.update(current_task, description=f"✅ {audio_file.name} - Concluído")
                            else:
                                failed += 1
                                progress.update(current_task, description=f"❌ {audio_file.name} - Erro na transcrição")
                        else:
                            # Para formato padrão, salvar individualmente
                            saved_path = self.process_local_audio(audio_file, transcriptions_folder, progress, current_task)
                            successful += 1
                            progress.update(current_task, description=f"✅ {audio_file.name} - Concluído")
                        
                    except Exception as e:
                        failed += 1
                        progress.update(current_task, description=f"❌ {audio_file.name} - Erro: {str(e)[:50]}...")
                        console.print(f"❌ [red]Erro ao processar {audio_file.name}: {e}[/red]")
                    
                    progress.update(main_task, advance=1)
                    progress.remove_task(current_task)
                
                progress.update(main_task, description="Processamento concluído!")
            
            # Se formato concatenado, salvar arquivo único
            if is_concatenated and all_transcripts:
                self.save_concatenated_transcript(all_transcripts, transcriptions_folder)
            
            # Mostrar resultado final
            self.show_batch_result(successful, failed, transcriptions_folder, is_concatenated)
            
        except KeyboardInterrupt:
            console.print("\n\n[yellow]⚠️ Processamento interrompido pelo usuário[/yellow]")
            console.print(f"✅ {successful} arquivos processados com sucesso")
            console.print(f"❌ {failed} arquivos falharam")
            input("\nPressione Enter para continuar...")
        except Exception as e:
            console.print(f"\n❌ [red]Erro no processamento em lote: {e}[/red]")
            input("\nPressione Enter para continuar...")
    
    def process_local_audio(self, audio_file: Path, output_folder: Path, progress, task_id):
        """Processa um arquivo de áudio local (MP4 ou MP3)"""
        # Determinar se precisa extrair áudio ou usar diretamente
        if audio_file.suffix.lower() == '.mp4':
            # Extrair áudio do MP4
            progress.update(task_id, description=f"Extraindo áudio: {audio_file.name}")
            audio_path = self.extract_audio_from_mp4(audio_file)
            needs_cleanup = True
        else:
            # MP3 - usar diretamente
            audio_path = str(audio_file)
            needs_cleanup = False
        
        try:
            # Transcrever áudio
            progress.update(task_id, description=f"Transcrevendo: {audio_file.name}")
            transcript = self.transcriber.transcribe_audio(audio_path)
            
            # Salvar transcrição
            progress.update(task_id, description=f"Salvando: {audio_file.name}")
            saved_path = self.save_local_transcript(transcript, audio_file.stem, output_folder)
            
            return saved_path
            
        finally:
            # Limpar arquivo de áudio temporário apenas se foi criado
            if needs_cleanup and os.path.exists(audio_path):
                os.remove(audio_path)
    
    def process_local_audio_for_concatenation(self, audio_file: Path, progress, task_id):
        """Processa um arquivo de áudio para formato concatenado (retorna dados sem salvar)"""
        # Determinar se precisa extrair áudio ou usar diretamente
        if audio_file.suffix.lower() == '.mp4':
            # Extrair áudio do MP4
            progress.update(task_id, description=f"Extraindo áudio: {audio_file.name}")
            audio_path = self.extract_audio_from_mp4(audio_file)
            needs_cleanup = True
            file_type = "video"
        else:
            # MP3 - usar diretamente
            audio_path = str(audio_file)
            needs_cleanup = False
            file_type = "audio"
        
        try:
            # Transcrever áudio
            progress.update(task_id, description=f"Transcrevendo: {audio_file.name}")
            transcript = self.transcriber.transcribe_audio(audio_path)
            
            # Retornar dados para concatenação
            return {
                'filename': audio_file.name,
                'file_type': file_type,
                'transcript': transcript
            }
            
        except Exception as e:
            print(f"Erro ao processar {audio_file.name}: {e}")
            return None
            
        finally:
            # Limpar arquivo de áudio temporário apenas se foi criado
            if needs_cleanup and os.path.exists(audio_path):
                os.remove(audio_path)
    
    def extract_audio_from_mp4(self, mp4_file: Path) -> str:
        """Extrai áudio de um arquivo MP4"""
        import subprocess
        
        # Arquivo de áudio temporário
        audio_path = f"/tmp/{mp4_file.stem}_audio.mp3"
        
        # Usar FFmpeg para extrair áudio
        cmd = [
            'ffmpeg', '-i', str(mp4_file),
            '-vn',  # Sem vídeo
            '-acodec', 'mp3',
            '-ab', '192k',  # Bitrate
            '-ar', '44100',  # Sample rate
            audio_path,
            '-y'  # Sobrescrever se existir
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise Exception(f"Erro ao extrair áudio: {result.stderr}")
        
        return audio_path
    
    def save_local_transcript(self, transcript: str, title: str, output_folder: Path) -> str:
        """Salva transcrição de arquivo local"""
        filename = f"{self.transcriber.sanitize_filename(title)}.md"
        filepath = output_folder / filename
        
        # Criar conteúdo markdown
        markdown_content = f"""# {title}

## Transcrição

{transcript}

---
*Transcrição gerada automaticamente usando Koryn*
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        return str(filepath)
    
    def save_concatenated_transcript(self, transcripts_data: list, output_folder: Path) -> str:
        """Salva transcrição concatenada em um único arquivo"""
        # Nome do arquivo concatenado
        filename = "transcricoes_concatenadas.md"
        filepath = output_folder / filename
        
        # Criar conteúdo markdown concatenado
        markdown_content = "# Transcrições Concatenadas\n\n"
        markdown_content += f"*Transcrições geradas automaticamente usando Koryn - {len(transcripts_data)} arquivos processados*\n\n"
        markdown_content += "---\n\n"
        
        for i, data in enumerate(transcripts_data, 1):
            file_type_label = data['file_type']
            filename = data['filename']
            transcript = data['transcript']
            
            markdown_content += f"**{file_type_label} - {filename}**\n\n"
            markdown_content += f"**Transcrição:**\n{transcript}\n\n"
            
            # Adicionar separador entre arquivos (exceto no último)
            if i < len(transcripts_data):
                markdown_content += "---\n\n"
        
        markdown_content += "\n---\n"
        markdown_content += "*Transcrições geradas automaticamente usando Koryn*"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        console.print(f"📋 [green]Transcrição concatenada salva em: {filepath}[/green]")
        return str(filepath)
    
    def show_batch_result(self, successful: int, failed: int, output_folder: Path, is_concatenated: bool = False):
        """Mostra resultado do processamento em lote"""
        total = successful + failed
        
        format_info = ""
        if is_concatenated:
            format_info = f"   📋 Formato: Concatenado (1 arquivo único)\n"
        else:
            format_info = f"   📄 Formato: Padrão ({successful} arquivos individuais)\n"
        
        result_panel = Panel(
            f"[green]🎉 Processamento em lote concluído![/green]\n\n"
            f"📊 Resultados:\n"
            f"   ✅ Sucessos: {successful}/{total}\n"
            f"   ❌ Falhas: {failed}/{total}\n"
            f"{format_info}"
            f"   📁 Pasta de saída: [cyan]{output_folder}[/cyan]\n\n"
            f"[yellow]💡 Dica:[/yellow] As transcrições estão salvas na pasta 'transcriptions'",
            title="📈 Relatório Final",
            style="green" if failed == 0 else "yellow"
        )
        console.print(result_panel)
        input("\nPressione Enter para continuar...")
    
    def show_about(self):
        """Mostra informações sobre o app"""
        about_text = """
[bold blue]🎬 Koryn - Transcritor de Vídeos do YouTube[/bold blue]

[dim]Versão: 1.0.0[/dim]

[yellow]Funcionalidades:[/yellow]
• 📥 Download automático de áudio do YouTube
• 🎵 Transcrição em lote de arquivos MP4 e MP3 locais
• 📄 Formato padrão: um arquivo por transcrição
• 📋 Formato concatenado: um arquivo único com todas as transcrições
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
• Transcrições em lote criam pasta 'transcriptions' automaticamente
• Suporte para arquivos MP4 (extrai áudio) e MP3 (usa diretamente)
• Formato concatenado gera arquivo 'transcricoes_concatenadas.md'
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
                
                elif action == "🎵 Transcrever pasta (MP4/MP3)":
                    self.batch_transcribe_folder()
                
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
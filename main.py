import os
import sys
import tempfile
from pathlib import Path
from typing import Optional
import re
import subprocess

import yt_dlp
from openai import OpenAI
from dotenv import load_dotenv
import inquirer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.text import Text
from rich import print as rprint

# Carregar variáveis de ambiente
load_dotenv()

# Console global para rich
console = Console()

class YouTubeTranscriber:
    def __init__(self):
        """Inicializa o transcritor com cliente OpenAI"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("❌ Erro: OPENAI_API_KEY não encontrada no ambiente.")
            print("💡 Dica: Crie um arquivo .env baseado no .env.example")
            sys.exit(1)
        
        self.client = OpenAI(api_key=api_key)
        self.transcricoes_dir = Path("transcricoes")
        self.transcricoes_dir.mkdir(exist_ok=True)
    
    def sanitize_filename(self, filename: str) -> str:
        """Remove caracteres inválidos do nome do arquivo"""
        # Remove caracteres especiais e substitui por underscore
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # Remove espaços extras e substitui por underscore
        filename = re.sub(r'\s+', '_', filename)
        # Limita o tamanho do nome
        if len(filename) > 100:
            filename = filename[:100]
        return filename
    
    def download_audio(self, url: str) -> tuple[str, str]:
        """
        Baixa o áudio de um vídeo do YouTube
        
        Args:
            url: URL do vídeo do YouTube
            
        Returns:
            tuple: (caminho_do_arquivo_audio, titulo_do_video)
        """
        print(f"🎬 Baixando áudio de: {url}")
        
        # Configurações do yt-dlp
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'outtmpl': '%(title)s.%(ext)s',
            'quiet': True,  # Reduz output verboso
        }
        
        with tempfile.TemporaryDirectory() as temp_dir:
            ydl_opts['outtmpl'] = os.path.join(temp_dir, '%(title)s.%(ext)s')
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                try:
                    # Extrair informações do vídeo
                    info = ydl.extract_info(url, download=False)
                    title = info.get('title', 'video_sem_titulo')
                    
                    print(f"📹 Título: {title}")
                    
                    # Baixar o áudio
                    ydl.download([url])
                    
                    # Encontrar o arquivo baixado
                    for file in os.listdir(temp_dir):
                        if file.endswith('.mp3'):
                            audio_path = os.path.join(temp_dir, file)
                            
                            # Mover para um local temporário persistente
                            final_audio_path = f"/tmp/{self.sanitize_filename(title)}.mp3"
                            os.rename(audio_path, final_audio_path)
                            
                            print("✅ Áudio baixado com sucesso!")
                            return final_audio_path, title
                            
                    raise Exception("Arquivo de áudio não encontrado após download")
                    
                except Exception as e:
                    print(f"❌ Erro ao baixar áudio: {str(e)}")
                    raise
    
    def get_audio_duration(self, audio_path: str) -> float:
        """
        Obtém a duração do áudio em segundos usando yt-dlp
        
        Args:
            audio_path: Caminho para o arquivo de áudio
            
        Returns:
            float: Duração em segundos
        """
        try:
            with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                info = ydl.extract_info(audio_path, download=False)
                return info.get('duration', 0)
        except:
            # Fallback: estimativa baseada no tamanho do arquivo
            file_size = os.path.getsize(audio_path)
            # Estimativa aproximada para MP3 192kbps: ~1.4MB por minuto
            estimated_minutes = file_size / (1.4 * 1024 * 1024)
            return estimated_minutes * 60

    def split_audio_if_needed(self, audio_path: str, max_duration: int = 600) -> list[str]:
        """
        Divide áudio em chunks se necessário (para arquivos > 10 minutos)
        
        Args:
            audio_path: Caminho para o arquivo de áudio
            max_duration: Duração máxima por chunk em segundos (padrão: 10 min)
            
        Returns:
            list: Lista de caminhos para os chunks de áudio
        """
        duration = self.get_audio_duration(audio_path)
        
        if duration <= max_duration:
            return [audio_path]
        
        print(f"⏱️ Áudio longo detectado ({duration/60:.1f} min). Dividindo em chunks...")
        
        chunks = []
        chunk_count = int(duration // max_duration) + 1
        
        for i in range(chunk_count):
            start_time = i * max_duration
            end_time = min((i + 1) * max_duration, duration)
            
            # Nome do chunk
            base_name = os.path.splitext(audio_path)[0]
            chunk_path = f"{base_name}_chunk_{i+1}.mp3"
            
            # Configuração do yt-dlp para extrair segmento
            ydl_opts = {
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'postprocessor_args': [
                    '-ss', str(start_time),
                    '-t', str(end_time - start_time)
                ],
                'outtmpl': chunk_path,
                'quiet': True,
            }
            
            try:
                # Usar FFmpeg para dividir o áudio
                cmd = [
                    'ffmpeg', '-i', audio_path,
                    '-ss', str(start_time),
                    '-t', str(end_time - start_time),
                    '-c', 'copy',
                    chunk_path,
                    '-y'  # Sobrescrever arquivo se existir
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    chunks.append(chunk_path)
                    print(f"  ✅ Chunk {i+1}/{chunk_count} criado: {(end_time-start_time)/60:.1f} min")
                else:
                    print(f"  ❌ Erro ao criar chunk {i+1}: {result.stderr}")
                    
            except Exception as e:
                print(f"  ❌ Erro ao dividir áudio: {e}")
                # Se falhar, retorna o arquivo original
                return [audio_path]
        
        return chunks if chunks else [audio_path]

    def transcribe_audio(self, audio_path: str) -> str:
        """
        Transcreve um arquivo de áudio usando OpenAI com chunking automático
        
        Args:
            audio_path: Caminho para o arquivo de áudio
            
        Returns:
            str: Texto transcrito
        """
        print("🎧 Transcrevendo áudio...")
        
        # Verificar duração e dividir se necessário
        audio_chunks = self.split_audio_if_needed(audio_path)
        
        if len(audio_chunks) == 1:
            # Áudio único - transcrição normal
            return self._transcribe_single_file(audio_chunks[0])
        else:
            # Múltiplos chunks - transcrever e combinar
            print(f"📝 Transcrevendo {len(audio_chunks)} chunks...")
            
            full_transcript = []
            for i, chunk_path in enumerate(audio_chunks):
                print(f"  🎧 Processando chunk {i+1}/{len(audio_chunks)}...")
                chunk_transcript = self._transcribe_single_file(chunk_path)
                full_transcript.append(chunk_transcript)
                
                # Limpar chunk temporário
                if chunk_path != audio_path:  # Não deletar arquivo original
                    try:
                        os.remove(chunk_path)
                    except:
                        pass
            
            combined_transcript = "\n\n".join(full_transcript)
            print("✅ Transcrição de todos os chunks concluída!")
            return combined_transcript

    def _transcribe_single_file(self, audio_path: str) -> str:
        """
        Transcreve um único arquivo de áudio
        
        Args:
            audio_path: Caminho para o arquivo de áudio
            
        Returns:
            str: Texto transcrito
        """
        try:
            with open(audio_path, "rb") as audio_file:
                # Usar whisper-1 para chunks ou gpt-4o-transcribe com prompt específico
                file_size = os.path.getsize(audio_path)
                duration = self.get_audio_duration(audio_path)
                
                # Se arquivo é grande ou longo, usar whisper-1 que é mais confiável
                if file_size > 15 * 1024 * 1024 or duration > 600:  # > 15MB ou > 10 min
                    model = "whisper-1"
                    extra_params = {}
                else:
                    model = "gpt-4o-transcribe"
                    # Prompt específico para evitar truncamento
                    extra_params = {
                        "prompt": "Transcreva todo o áudio completamente. Não omita, resuma ou corte nada. Inclua todas as palavras faladas do início ao fim do áudio."
                    }
                
                transcript = self.client.audio.transcriptions.create(
                    model=model,
                    file=audio_file,
                    **extra_params
                )
            
            return transcript.text
            
        except Exception as e:
            print(f"❌ Erro ao transcrever áudio: {str(e)}")
            raise
    
    def save_transcript(self, transcript: str, title: str) -> str:
        """
        Salva a transcrição em um arquivo markdown
        
        Args:
            transcript: Texto da transcrição
            title: Título do vídeo
            
        Returns:
            str: Caminho do arquivo salvo
        """
        filename = f"{self.sanitize_filename(title)}.md"
        filepath = self.transcricoes_dir / filename
        
        # Criar conteúdo markdown
        markdown_content = f"""# {title}

## Transcrição

{transcript}

---
*Transcrição gerada automaticamente usando Koryn*
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        print(f"💾 Transcrição salva em: {filepath}")
        return str(filepath)
    
    def process_video(self, url: str, verbose: bool = False) -> str:
        """
        Processa um vídeo completo: download, transcrição e salvamento
        
        Args:
            url: URL do vídeo do YouTube
            verbose: Se deve mostrar informações detalhadas
            
        Returns:
            str: Caminho do arquivo de transcrição salvo
        """
        try:
            # 1. Baixar áudio
            audio_path, title = self.download_audio(url)
            
            # Mostrar informações do arquivo se verbose
            if verbose:
                file_size = os.path.getsize(audio_path)
                duration = self.get_audio_duration(audio_path)
                print(f"📊 Informações do áudio:")
                print(f"   📏 Tamanho: {file_size / (1024*1024):.1f} MB")
                print(f"   ⏱️ Duração: {duration/60:.1f} minutos")
                print(f"   📁 Arquivo: {audio_path}")
            
            # 2. Transcrever
            transcript = self.transcribe_audio(audio_path)
            
            # Mostrar estatísticas da transcrição se verbose
            if verbose:
                word_count = len(transcript.split())
                char_count = len(transcript)
                print(f"📈 Estatísticas da transcrição:")
                print(f"   📝 Palavras: {word_count}")
                print(f"   🔤 Caracteres: {char_count}")
            
            # 3. Salvar transcrição
            saved_path = self.save_transcript(transcript, title)
            
            # 4. Limpar arquivo temporário
            if os.path.exists(audio_path):
                os.remove(audio_path)
                if verbose:
                    print(f"🧹 Arquivo temporário removido: {audio_path}")
            
            return saved_path
            
        except Exception as e:
            print(f"❌ Erro no processamento: {str(e)}")
            sys.exit(1)

class KorynApp:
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

def main():
    """Função principal - redireciona para interface interativa"""
    import sys
    import os
    
    # Verificar se argumentos foram passados (uso tradicional)
    if len(sys.argv) > 1:
        # Usar interface tradicional com argumentos
        import argparse
        
        parser = argparse.ArgumentParser(
            description="🎬 Koryn - Transcritor de vídeos do YouTube",
            epilog="Para interface interativa, execute sem argumentos: uv run main.py"
        )
        
        parser.add_argument("url", help="URL do vídeo do YouTube para transcrever")
        parser.add_argument("-v", "--verbose", action="store_true", help="Modo verboso")
        
        args = parser.parse_args()
        
        # Validar URL
        if not ("youtube.com" in args.url or "youtu.be" in args.url):
            print("❌ Erro: Por favor, forneça uma URL válida do YouTube")
            sys.exit(1)
        
        # Processar vídeo usando interface tradicional
        print("🎬 Koryn - Transcritor de Vídeos do YouTube")
        print("=" * 50)
        
        try:
            transcriber = YouTubeTranscriber()
            saved_path = transcriber.process_video(args.url, verbose=args.verbose)
            
            print("\n🎉 Processamento concluído!")
            print(f"📄 Arquivo salvo: {saved_path}")
            
        except Exception as e:
            print(f"❌ Erro: {e}")
            sys.exit(1)
    
    else:
        # Usar interface interativa
        try:
            from cli_interactive import KorynInteractiveApp
            load_dotenv()
            app = KorynInteractiveApp()
            app.run()
        except ImportError:
            console.print("❌ [red]Erro: Dependências para interface interativa não encontradas[/red]")
            console.print("💡 [yellow]Execute: uv add rich inquirer[/yellow]")

if __name__ == "__main__":
    main()

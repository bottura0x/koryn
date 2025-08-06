import argparse
import os
import sys
import tempfile
from pathlib import Path
from typing import Optional
import re

import yt_dlp
from openai import OpenAI
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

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
    
    def transcribe_audio(self, audio_path: str) -> str:
        """
        Transcreve um arquivo de áudio usando OpenAI
        
        Args:
            audio_path: Caminho para o arquivo de áudio
            
        Returns:
            str: Texto transcrito
        """
        print("🎧 Transcrevendo áudio...")
        
        try:
            with open(audio_path, "rb") as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model="gpt-4o-transcribe",
                    file=audio_file
                )
            
            print("✅ Transcrição concluída!")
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
    
    def process_video(self, url: str) -> str:
        """
        Processa um vídeo completo: download, transcrição e salvamento
        
        Args:
            url: URL do vídeo do YouTube
            
        Returns:
            str: Caminho do arquivo de transcrição salvo
        """
        try:
            # 1. Baixar áudio
            audio_path, title = self.download_audio(url)
            
            # 2. Transcrever
            transcript = self.transcribe_audio(audio_path)
            
            # 3. Salvar transcrição
            saved_path = self.save_transcript(transcript, title)
            
            # 4. Limpar arquivo temporário
            if os.path.exists(audio_path):
                os.remove(audio_path)
            
            return saved_path
            
        except Exception as e:
            print(f"❌ Erro no processamento: {str(e)}")
            sys.exit(1)

def main():
    """Função principal do CLI"""
    parser = argparse.ArgumentParser(
        description="🎬 Koryn - Transcritor de vídeos do YouTube",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  python main.py https://www.youtube.com/watch?v=dQw4w9WgXcQ
  uv run main.py "https://youtu.be/dQw4w9WgXcQ"
  
Certifique-se de ter configurado sua OPENAI_API_KEY no arquivo .env
        """
    )
    
    parser.add_argument(
        "url",
        help="URL do vídeo do YouTube para transcrever"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Modo verboso (mais detalhes)"
    )
    
    args = parser.parse_args()
    
    # Banner
    print("🎬 Koryn - Transcritor de Vídeos do YouTube")
    print("=" * 50)
    
    # Validar URL
    if not ("youtube.com" in args.url or "youtu.be" in args.url):
        print("❌ Erro: Por favor, forneça uma URL válida do YouTube")
        sys.exit(1)
    
    # Processar vídeo
    transcriber = YouTubeTranscriber()
    saved_path = transcriber.process_video(args.url)
    
    print("\n🎉 Processamento concluído!")
    print(f"📄 Arquivo salvo: {saved_path}")

if __name__ == "__main__":
    main()

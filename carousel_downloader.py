#!/usr/bin/env python3
"""
Script para download de carrosséis do Instagram usando instaloader.

Este script permite fazer download de carrosséis do Instagram fornecendo apenas a URL.
As imagens são salvas em data/carousels/{shortcode}/ com numeração sequencial.

Uso:
    python carousel_downloader.py https://www.instagram.com/p/SHORTCODE/
"""

import os
import re
import sys
import shutil
from pathlib import Path
from typing import Optional
import instaloader
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn


class CarouselDownloader:
    """Classe para download de carrosséis do Instagram."""
    
    def __init__(self):
        self.console = Console()
        self.loader = instaloader.Instaloader(
            download_videos=False,  # Apenas imagens
            download_comments=False,
            download_geotags=False,
            save_metadata=False,
            compress_json=False,
        )
    
    def extract_shortcode(self, url: str) -> Optional[str]:
        """
        Extrai o shortcode de uma URL do Instagram.
        
        Args:
            url: URL do carrossel do Instagram
            
        Returns:
            Shortcode extraído ou None se inválido
        """
        # Padrões possíveis de URL do Instagram
        patterns = [
            r'instagram\.com/p/([A-Za-z0-9_-]+)',
            r'instagram\.com/reel/([A-Za-z0-9_-]+)',
            r'instagr\.am/p/([A-Za-z0-9_-]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None
    
    def create_carousel_directory(self, shortcode: str) -> Path:
        """
        Cria o diretório para salvar as imagens do carrossel.
        
        Args:
            shortcode: Shortcode do carrossel
            
        Returns:
            Path do diretório criado
        """
        carousel_dir = Path("data/carousels") / shortcode
        carousel_dir.mkdir(parents=True, exist_ok=True)
        return carousel_dir
    
    def download_carousel(self, url: str) -> bool:
        """
        Faz o download completo de um carrossel do Instagram.
        
        Args:
            url: URL do carrossel do Instagram
            
        Returns:
            True se o download foi bem-sucedido, False caso contrário
        """
        # Extrair shortcode da URL
        shortcode = self.extract_shortcode(url)
        if not shortcode:
            self.console.print("❌ [red]URL inválida! Verifique se é uma URL válida do Instagram.[/red]")
            return False
        
        self.console.print(f"🔍 [blue]Shortcode detectado:[/blue] {shortcode}")
        
        # Criar diretório de destino
        carousel_dir = self.create_carousel_directory(shortcode)
        self.console.print(f"📁 [green]Diretório criado:[/green] {carousel_dir}")
        
        try:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=self.console
            ) as progress:
                task = progress.add_task("Baixando carrossel...", total=None)
                
                # Obter o post pelo shortcode
                post = instaloader.Post.from_shortcode(self.loader.context, shortcode)
                
                if not post.typename == 'GraphSidecar':
                    self.console.print("⚠️  [yellow]Este post não é um carrossel. Tentando download mesmo assim...[/yellow]")
                
                # Diretório temporário para download
                temp_dir = Path("temp_download")
                temp_dir.mkdir(exist_ok=True)
                
                try:
                    # Download usando instaloader
                    try:
                        self.loader.download_post(post, target=temp_dir)
                    except Exception as download_error:
                        # Mesmo com erros 403, o instaloader pode ter baixado algumas imagens
                        self.console.print(f"⚠️  [yellow]Aviso durante download:[/yellow] {str(download_error)}")
                        self.console.print("🔄 [blue]Verificando se alguma imagem foi baixada mesmo assim...[/blue]")
                    
                    # Buscar TODOS os arquivos de imagem no diretório temporário
                    # Não importa o padrão de nomenclatura
                    image_extensions = ['.jpg', '.jpeg', '.png', '.webp']
                    downloaded_files = []
                    
                    for ext in image_extensions:
                        downloaded_files.extend(list(temp_dir.glob(f"*{ext}")))
                        downloaded_files.extend(list(temp_dir.glob(f"*{ext.upper()}")))
                    
                    # Filtrar apenas arquivos de imagem válidos
                    valid_images = []
                    for file_path in downloaded_files:
                        if file_path.is_file() and file_path.suffix.lower() in image_extensions:
                            valid_images.append(file_path)
                    
                    if not valid_images:
                        self.console.print("❌ [red]Nenhuma imagem foi baixada. Verifique se o post existe e é público.[/red]")
                        # Listar arquivos no diretório para debug
                        all_files = list(temp_dir.glob("*"))
                        if all_files:
                            self.console.print(f"🔍 [yellow]Arquivos encontrados no diretório temporário:[/yellow]")
                            for f in all_files:
                                self.console.print(f"   - {f.name}")
                        return False
                    
                    # Ordenar arquivos por nome para tentar manter a ordem do carrossel
                    valid_images.sort(key=lambda x: x.name)
                    
                    progress.update(task, description="Organizando imagens...")
                    
                    # Mover e renumerar arquivos
                    for i, file_path in enumerate(valid_images, 1):
                        new_name = f"{i}.jpg"
                        new_path = carousel_dir / new_name
                        
                        try:
                            shutil.move(str(file_path), str(new_path))
                            self.console.print(f"✅ [green]Imagem salva:[/green] {new_name}")
                        except Exception as move_error:
                            self.console.print(f"⚠️  [yellow]Erro ao mover {file_path.name}:[/yellow] {str(move_error)}")
                            # Tentar copiar em vez de mover
                            try:
                                shutil.copy2(str(file_path), str(new_path))
                                self.console.print(f"✅ [green]Imagem copiada:[/green] {new_name}")
                            except Exception as copy_error:
                                self.console.print(f"❌ [red]Falha ao salvar {file_path.name}:[/red] {str(copy_error)}")
                                continue
                    
                    # Contar quantas imagens foram realmente salvas
                    saved_images = list(carousel_dir.glob("*.jpg"))
                    
                    if saved_images:
                        self.console.print(f"\n🎉 [bold green]Download concluído![/bold green]")
                        self.console.print(f"📂 [blue]Localização:[/blue] {carousel_dir.absolute()}")
                        self.console.print(f"📸 [blue]Total de imagens:[/blue] {len(saved_images)}")
                        return True
                    else:
                        self.console.print("❌ [red]Nenhuma imagem foi salva com sucesso.[/red]")
                        return False
                
                finally:
                    # Limpar diretório temporário
                    if temp_dir.exists():
                        shutil.rmtree(temp_dir)
                
        except instaloader.exceptions.InstaloaderException as e:
            self.console.print(f"❌ [red]Erro do Instagram:[/red] {str(e)}")
            return False
        except Exception as e:
            self.console.print(f"❌ [red]Erro inesperado:[/red] {str(e)}")
            return False


def main():
    """Função principal do script."""
    console = Console()
    
    # Exibir cabeçalho
    console.print("🎠 [bold blue]Instagram Carousel Downloader[/bold blue]")
    console.print("=" * 50)
    
    # Verificar se URL foi fornecida como argumento
    if len(sys.argv) == 2:
        url = sys.argv[1]
    else:
        # Modo interativo - solicitar URL
        console.print("\n📝 [yellow]Digite a URL do carrossel do Instagram:[/yellow]")
        try:
            url = input("🔗 URL: ").strip()
        except KeyboardInterrupt:
            console.print("\n\n👋 [yellow]Operação cancelada pelo usuário.[/yellow]")
            sys.exit(0)
        
        if not url:
            console.print("❌ [red]URL não pode estar vazia![/red]")
            sys.exit(1)
    
    console.print(f"\n🚀 [bold blue]Iniciando download do carrossel...[/bold blue]")
    console.print(f"🔗 [blue]URL:[/blue] {url}\n")
    
    # Criar instância do downloader e executar
    downloader = CarouselDownloader()
    success = downloader.download_carousel(url)
    
    if success:
        console.print("\n✨ [bold green]Processo concluído com sucesso![/bold green]")
        sys.exit(0)
    else:
        console.print("\n💥 [bold red]Processo falhou. Verifique os detalhes acima.[/bold red]")
        sys.exit(1)


if __name__ == "__main__":
    main()

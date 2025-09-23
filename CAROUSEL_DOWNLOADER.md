# 📸 Carousel Downloader - Instagram

Script simples e prático para fazer download de carrosséis do Instagram.

## ✨ Funcionalidades

- ✅ Download de carrosséis completos do Instagram
- ✅ Extração automática do shortcode da URL
- ✅ Organização em diretórios por shortcode
- ✅ Numeração sequencial das imagens (1.jpg, 2.jpg, 3.jpg...)
- ✅ Interface amigável com progress indicators
- ✅ Tratamento de erros robusto

## 📋 Pré-requisitos

Instale as dependências necessárias:

```bash
# Se estiver usando uv (recomendado)
uv sync

# Ou com pip
pip install instaloader rich
```

## 🚀 Como usar

### Modo 1: Interface interativa (recomendado)

```bash
python carousel_downloader.py
```

O script irá solicitar a URL do carrossel:

```
🎠 Instagram Carousel Downloader
==================================================

📝 Digite a URL do carrossel do Instagram:
🔗 URL: [cole aqui a URL e pressione Enter]
```

### Modo 2: Linha de comando

```bash
python carousel_downloader.py https://www.instagram.com/p/SHORTCODE/
```

### Exemplos:

```bash
# Modo interativo (mais fácil)
python carousel_downloader.py
# Em seguida, cole: https://www.instagram.com/p/ABC123DEF456/

# Modo direto
python carousel_downloader.py https://www.instagram.com/p/ABC123DEF456/

# Também funciona com URLs de reels que são carrosséis
python carousel_downloader.py https://www.instagram.com/reel/XYZ789ABC123/
```

## 📁 Estrutura de arquivos

O script organiza automaticamente os downloads na seguinte estrutura:

```
data/
└── carousels/
    └── ABC123DEF456/          # Diretório com o shortcode
        ├── 1.jpg              # Primeira imagem do carrossel
        ├── 2.jpg              # Segunda imagem
        ├── 3.jpg              # Terceira imagem
        └── ...                # E assim por diante
```

## ⚠️ Limitações e considerações

- ⚠️ **Posts privados**: O script só consegue baixar posts públicos
- ⚠️ **Rate limiting**: O Instagram pode limitar muitas requisições seguidas
- ⚠️ **Posts individuais**: Funciona melhor com carrosséis, mas tenta baixar posts individuais também
- ⚠️ **Vídeos**: O script é configurado apenas para imagens (não baixa vídeos)

## 🛠️ Resolução de problemas

### Erro: "Post não encontrado"
- Verifique se a URL está correta
- Confirme se o post é público
- Tente novamente após alguns minutos

### Erro: "URL inválida"
- Certifique-se de usar a URL completa do Instagram
- Formatos aceitos:
  - `https://www.instagram.com/p/SHORTCODE/`
  - `https://www.instagram.com/reel/SHORTCODE/`
  - `https://instagr.am/p/SHORTCODE/`

### Erro de dependências
```bash
# Reinstale as dependências
uv sync
# ou
pip install -r requirements.txt
```

## 📝 Exemplo de saída

### Modo interativo:

```
🎠 Instagram Carousel Downloader
==================================================

📝 Digite a URL do carrossel do Instagram:
🔗 URL: https://www.instagram.com/p/ABC123DEF456/

🚀 Iniciando download do carrossel...
🔗 URL: https://www.instagram.com/p/ABC123DEF456/

🔍 Shortcode detectado: ABC123DEF456
📁 Diretório criado: data/carousels/ABC123DEF456
⠋ Baixando carrossel...
✅ Imagem salva: 1.jpg
✅ Imagem salva: 2.jpg
✅ Imagem salva: 3.jpg

🎉 Download concluído!
📂 Localização: /caminho/para/data/carousels/ABC123DEF456
📸 Total de imagens: 3

✨ Processo concluído com sucesso!
```

## 🔧 Personalização

Se quiser modificar o comportamento do script, você pode editar as seguintes configurações no arquivo `carousel_downloader.py`:

- **Diretório de destino**: Modifique `Path("data/carousels")` na linha do método `create_carousel_directory`
- **Formato das imagens**: Altere a extensão na linha `new_name = f"{i}.jpg"`
- **Download de vídeos**: Mude `download_videos=False` para `True` no construtor do `Instaloader`

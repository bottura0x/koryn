# 🎬 Koryn - Transcritor de Vídeos do YouTube

Koryn é uma ferramenta CLI simples e poderosa para transcrever vídeos do YouTube automaticamente usando a API da OpenAI.

## ✨ Características

- 📥 Download automático de áudio de vídeos do YouTube
- 🎧 Transcrição usando o modelo `gpt-4o-transcribe` da OpenAI
- 📝 Salvamento automático em formato Markdown
- 🚀 Interface CLI simples e intuitiva
- 🗂️ Organização automática de arquivos
- ✅ Nomes de arquivo seguros e padronizados

## 🚀 Instalação e Configuração

### 1. Instalar dependências
```bash
uv install
```

### 2. Configurar API da OpenAI
Copie o arquivo de exemplo e configure sua chave da API:

```bash
cp .env.example .env
```

Edite o arquivo `.env` e adicione sua chave da OpenAI:
```
OPENAI_API_KEY=sua_chave_real_aqui
```

> 💡 **Dica**: Você pode obter sua chave da API em [platform.openai.com](https://platform.openai.com/api-keys)

## 📖 Como Usar

### Uso Básico
```bash
# Transcrever um vídeo do YouTube
uv run main.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Ou com URL curta
uv run main.py "https://youtu.be/VIDEO_ID"
```

### Opções Disponíveis
```bash
# Mostrar ajuda
uv run main.py --help

# Modo verboso (mais detalhes)
uv run main.py -v "URL_DO_VIDEO"
```

### Exemplos
```bash
# Transcrever uma apresentação
uv run main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Transcrever com output verboso
uv run main.py -v "https://youtu.be/dQw4w9WgXcQ"
```

## 📁 Estrutura de Arquivos

```
koryn/
├── main.py              # Aplicação principal
├── transcricoes/        # Pasta onde ficam as transcrições
│   ├── Video_1.md      # Transcrição do Video 1
│   └── Video_2.md      # Transcrição do Video 2
├── .env                 # Suas configurações (não commitado)
├── .env.example         # Exemplo de configuração
└── README.md           # Este arquivo
```

## 📝 Formato das Transcrições

As transcrições são salvas como arquivos Markdown com a seguinte estrutura:

```markdown
# Título do Vídeo

## Transcrição

[Texto transcrito aqui...]

---
*Transcrição gerada automaticamente usando Koryn*
```

## 🛠️ Funcionalidades Técnicas

- **Download de Áudio**: Usa `yt-dlp` para extrair áudio em alta qualidade
- **Transcrição**: Utiliza o modelo `gpt-4o-transcribe` da OpenAI
- **Limpeza**: Remove arquivos temporários automaticamente
- **Validação**: Verifica URLs do YouTube antes de processar
- **Sanitização**: Nomes de arquivo seguros e compatíveis

## 🚨 Requisitos

- Python 3.11+
- Chave da API OpenAI
- Conexão com internet
- FFmpeg (instalado automaticamente pelo yt-dlp)

## 📄 Licença

Este projeto está sob a licença MIT.

## 🤝 Contribuindo

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças (`git commit -am 'Adiciona nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

## 🐛 Problemas Conhecidos

Se você encontrar problemas:

1. **Erro de API Key**: Verifique se o arquivo `.env` está configurado corretamente
2. **Erro de Download**: Alguns vídeos podem ter restrições de download
3. **Erro de Transcrição**: Verifique se você tem créditos suficientes na OpenAI

## 💡 Dicas

- Vídeos mais curtos são processados mais rapidamente
- O modelo `gpt-4o-transcribe` oferece alta qualidade de transcrição
- As transcrições ficam organizadas na pasta `transcricoes/`
- Nomes de arquivo são automaticamente sanitizados para compatibilidade

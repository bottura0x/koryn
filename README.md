# 🎬 Koryn - Transcritor de Vídeos do YouTube

Koryn é uma ferramenta CLI simples e poderosa para transcrever vídeos do YouTube automaticamente usando a API da OpenAI.

## ✨ Características

- 📥 Download automático de áudio de vídeos do YouTube
- 🎧 Transcrição usando modelos OpenAI avançados (`gpt-4o-transcribe` e `whisper-1`)
- 📝 Salvamento automático em formato Markdown
- 🎮 Interface CLI interativa e amigável
- ⚡ Divisão automática para vídeos longos (>10 min)
- 🛡️ Seleção inteligente de modelo baseada no tamanho
- 🗂️ Organização automática de arquivos
- ✅ Nomes de arquivo seguros e padronizados
- 📊 Estatísticas detalhadas de transcrição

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

### 🎮 Interface Interativa (Recomendado)
```bash
# Executar interface interativa
uv run main.py
```

A interface interativa oferece:
- 🎬 Menu para transcrever novos vídeos
- 📁 Visualização de transcrições existentes  
- ⚙️ Configurações avançadas
- 📖 Abrir/deletar transcrições
- ℹ️ Informações sobre o app

### ⌨️ Uso Tradicional por Linha de Comando
```bash
# Transcrever um vídeo do YouTube
uv run main.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Modo verboso (mais detalhes)
uv run main.py -v "https://youtu.be/VIDEO_ID"
```

### Exemplos
```bash
# Interface interativa (recomendado)
uv run main.py

# Linha de comando tradicional
uv run main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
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

- **Interface Interativa**: Menu amigável com Rich e Inquirer
- **Download de Áudio**: Usa `yt-dlp` para extrair áudio em alta qualidade  
- **Transcrição Inteligente**: 
  - `gpt-4o-transcribe` para arquivos pequenos/médios (melhor qualidade)
  - `whisper-1` para arquivos grandes (>15MB) ou longos (>10min)
- **Chunking Automático**: Divide vídeos longos em segmentos de 10 minutos
- **Gerenciamento de Arquivos**: Visualizar, abrir e deletar transcrições
- **Configurações**: Modo verboso, duração de chunks, configuração de API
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

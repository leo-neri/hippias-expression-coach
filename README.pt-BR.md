# Hippias - Software de Treinamento de Expressividade

Hippias é uma aplicação web interativa desenvolvida com Django que ajuda usuários a melhorarem suas habilidades de comunicação através de feedback em tempo real sobre expressões faciais, linguagem corporal e características vocais.

## Características

- Análise em tempo real de expressões faciais usando MediaPipe
- Feedback sobre engajamento e atenção
- Interface intuitiva e responsiva com Django HTMX
- Processamento local (offline-first)
- Dicas personalizadas para melhoria
- Sistema de gamificação para engajamento do usuário
- API REST para integração com outros sistemas
- Análise de voz em tempo real com PocketSphinx

## Requisitos do Sistema

- Python 3.8 ou superior
- Webcam
- Microfone
- Navegador moderno com suporte a WebRTC
- Sistema operacional: Windows, Linux ou macOS

## Dependências Principais

- Django >= 5.1.3
- Channels >= 4.0.0
- MediaPipe >= 0.10.8
- OpenCV Python >= 4.8.1
- PocketSphinx >= 5.0.2
- Django HTMX >= 1.17.2
- Librosa >= 0.10.2
- NumPy >= 1.26.2

## Instalação

1. Clone o repositório:
```bash
git clone [URL_DO_REPOSITÓRIO]
cd hippias
```

2. Crie e ative um ambiente virtual:
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

4. Execute as migrações:
```bash
python manage.py migrate
```

5. Inicie o servidor de desenvolvimento:
```bash
python manage.py runserver
```

6. Acesse a aplicação em `http://localhost:8000`

## Arquitetura do Projeto

O projeto está organizado nos seguintes módulos principais:

- `core/`: Aplicação principal
  - Interface do usuário
  - Lógica de negócios central
  - Integração entre módulos

- `expressions/`: Módulo de análise facial
  - Detecção de expressões faciais
  - Análise de emoções
  - Tracking de pontos faciais

- `speech/`: Módulo de análise de voz
  - Processamento de áudio
  - Análise de características vocais
  - Feedback sobre entonação

- `gameplay/`: Sistema de gamificação
  - Pontuação
  - Níveis e progressão
  - Desafios e conquistas

- `users/`: Gestão de usuários
  - Autenticação
  - Perfis
  - Histórico de progresso

- `api/`: API REST
  - Endpoints para integração
  - Documentação da API
  - Autenticação via token

## Configuração do Ambiente de Desenvolvimento

### Configurações Adicionais

1. Certifique-se de ter as bibliotecas do sistema necessárias:
   - Para Linux:
     ```bash
     sudo apt-get install python3-dev portaudio19-dev
     ```
   - Para Windows:
     - Instale o Visual C++ Build Tools

2. Configure as variáveis de ambiente:
   - Crie um arquivo `.env` na raiz do projeto
   - Copie o conteúdo de `.env.example` (se disponível)
   - Ajuste as variáveis conforme necessário

### Desenvolvimento

1. Para rodar os testes:
```bash
python manage.py test
```

2. Para criar um superusuário:
```bash
python manage.py createsuperuser
```

## Contribuindo

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/NovaFuncionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/NovaFuncionalidade`)
5. Abra um Pull Request

### Guia de Estilo

- Siga a PEP 8 para código Python
- Use type hints quando possível
- Documente novas funções e classes
- Adicione testes para novas funcionalidades

## Segurança

- Mantenha o `SECRET_KEY` seguro em produção
- Use HTTPS em ambiente de produção
- Configure corretamente o `ALLOWED_HOSTS`
- Mantenha as dependências atualizadas

## Licença

Este projeto está licenciado sob a licença MIT - veja o arquivo LICENSE.md para detalhes.

## Suporte

Para suporte, abra uma issue no GitHub ou entre em contato através do email de suporte.

---

Desenvolvido com ❤️ pela equipe Hippias

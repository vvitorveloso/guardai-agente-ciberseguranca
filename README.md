# GuardAI — Agente Inteligente para Cibersegurança e Análise de Vulnerabilidades

Projeto final do **Bootcamp AWS - Cibersegurança** (DIO): um agente de IA especializado em cibersegurança defensiva, construído sobre o **Hermes Agent**, capaz de analisar código e configurações, identificar vulnerabilidades, classificar o risco e propor correções verificáveis.

## O que o GuardAI faz

- Analisa arquivos de código (ex.: Python) e configurações (ex.: políticas IAM da AWS) em busca de vulnerabilidades;
- Explica cada achado em linguagem clara, citando a evidência exata (arquivo/linha/trecho);
- Classifica **impacto**, **probabilidade** e **severidade** (Baixa, Média, Alta, Crítica) para priorizar correções;
- Propõe a correção mínima com código corrigido e indica **como validar** que o problema foi resolvido;
- Atua de forma defensiva: não executa ataques nem gera código ofensivo.

## Arquitetura

```text
Usuário ──> Hermes Agent ──> AGENTS.md (regras + tabela de skills)
                              ├── agent/persona.md            (identidade, tom, limites)
                              ├── agent/knowledge/            (base de conhecimento)
                              │     └── security-basics.md
                              └── skills/
                                    └── vulnerability-analysis/
                                          ├── SKILL.md        (procedimento + formato de saída)
                                          └── README.md
```

- **`AGENTS.md`** — ponto de entrada: descrição do agente, regras de comportamento e tabela de skills (nome, descrição, quando usar).
- **`agent/persona.md`** — persona: identidade, missão, princípios, limites e formato padrão de resposta.
- **`agent/knowledge/security-basics.md`** — base de conhecimento: princípios (CIA, menor privilégio, defesa em profundidade, responsabilidade compartilhada na AWS), catálogo de vulnerabilidades frequentes com correção, boas práticas AWS/IAM (MFA, GuardDuty, KMS) e critérios de severidade.
- **`skills/vulnerability-analysis/SKILL.md`** — a skill de análise: entradas aceitas, procedimento passo a passo, catálogo mínimo de verificações, formato de saída obrigatório e salvaguardas.
- **`examples/app.py`** — arquivo de teste com vulnerabilidades intencionais.
- **`examples/app_corrigido.py`** — versão corrigida conforme as recomendações do agente.

## Como instalar e usar

1. Instale o **Hermes Agent** seguindo a documentação oficial da ferramenta;
2. Clone este repositório e aponte o Hermes para a pasta clonada como diretório do agente (é onde está o `AGENTS.md`);
3. Inicie uma conversa com o agente e peça, por exemplo:

> Analise o arquivo `examples/app.py` em busca de vulnerabilidades e sugira correções.

> Revise esta política IAM e aponte permissões excessivas.

> Explique o que é SQL Injection e como prevenir em Python.

## Teste realizado

Arquivo analisado: [`examples/app.py`](examples/app.py) — código Python com vulnerabilidades inseridas intencionalmente para o teste. Prompt usado:

> Analise o arquivo `examples/app.py` em busca de vulnerabilidades e sugira correções.

### Resultado da análise (formato padronizado do GuardAI)

**Resumo:** foram encontrados 4 achados — SQL Injection, injeção de comando, senha hardcoded e XSS refletido. Os dois primeiros permitem comprometimento direto e devem ser corrigidos primeiro.

#### Achado 1 — SQL Injection
- **Evidência:** `examples/app.py`, função `buscar_usuario`: `consulta = "SELECT * FROM usuarios WHERE nome = '" + nome + "'"`
- **Impacto:** leitura/alteração indevida do banco de dados, possível bypass de autenticação.
- **Probabilidade:** Alta — basta controlar o parâmetro `nome`.
- **Severidade:** Crítica.
- **Correção recomendada:** consulta parametrizada: `cursor.execute("SELECT * FROM usuarios WHERE nome = ?", (nome,))`.
- **Como validar:** em ambiente local de teste, buscar por uma entrada com aspas/comentário SQL e confirmar que ela é tratada como texto comum, sem alterar a consulta.

#### Achado 2 — Injeção de comando do sistema
- **Evidência:** `examples/app.py`, função `ping`: `os.system("ping -c 1 " + host)`
- **Impacto:** execução arbitrária de comandos no servidor com os privilégios do processo.
- **Probabilidade:** Alta — o parâmetro `host` vai direto para o shell.
- **Severidade:** Crítica.
- **Correção recomendada:** validar o host com allowlist (regex de hostname/IP) e usar `subprocess.run(["ping", "-c", "1", host])` sem shell.
- **Como validar:** tentar um host com separador de comando (`;`, `&&`) em teste local e confirmar rejeição/erro de validação.

#### Achado 3 — Senha hardcoded
- **Evidência:** `examples/app.py`, topo do arquivo: `SENHA_ADMIN = "admin123"` (valor fictício de teste).
- **Impacto:** qualquer pessoa com acesso ao código/repositório conhece a credencial; senha fraca e reutilizável.
- **Probabilidade:** Média — depende do acesso ao código, mas o vazamento é permanente no histórico do Git.
- **Severidade:** Alta.
- **Correção recomendada:** ler de variável de ambiente ou cofre de segredos (ex.: AWS Secrets Manager); se fosse real, revogar/rotacionar imediatamente.
- **Como validar:** buscar segredos no repositório (ex.: scanner de segredos) e confirmar ausência; aplicação sobe com a variável definida no ambiente.

#### Achado 4 — XSS refletido
- **Evidência:** `examples/app.py`, função `pagina_boas_vindas`: retorno de HTML com `nome` sem escape.
- **Impacto:** execução de script no navegador da vítima (roubo de sessão, ações em nome do usuário).
- **Probabilidade:** Média — exige que a vítima acesse a página com entrada controlada pelo atacante.
- **Severidade:** Alta.
- **Correção recomendada:** escapar a saída com `html.escape(nome)` ou usar template com autoescape.
- **Como validar:** em teste local, passar uma tag HTML como nome e confirmar que ela aparece como texto, sem ser interpretada.

**Próximos passos:** aplicar as correções (versão pronta em [`examples/app_corrigido.py`](examples/app_corrigido.py)), rotacionar qualquer credencial real que já tenha estado em código e adicionar verificação automática (SAST + scanner de segredos) no pipeline.

## Melhoria implementada

**Formato de saída padronizado com impacto, probabilidade e severidade.** A skill `vulnerability-analysis` obriga o agente a responder sempre no mesmo formato (Resumo → Achados com Evidência/Impacto/Probabilidade/Severidade/Correção/Como validar → Próximos passos), ordenando os achados da maior para a menor severidade. Isso torna as análises comparáveis entre si, facilita priorizar correções e evita respostas genéricas sem evidência.

## Limitações e salvaguardas

- Análise **estática** do material fornecido: o agente não executa o código nem testa sistemas reais;
- Pode não enxergar vulnerabilidades que dependem de contexto externo (infraestrutura, dependências, fluxo completo da aplicação);
- Não substitui SAST/DAST, auditoria profissional ou revisão humana em produção;
- Não realiza pentest/exploração sem autorização do dono do sistema e não gera malware ou exploit pronto para uso;
- Nunca repete segredo real encontrado — orienta revogação/rotação e uso de cofre de segredos;
- Quando falta contexto, declara a hipótese adotada ou pergunta antes de concluir.

## Estrutura do repositório

```text
.
├── AGENTS.md
├── README.md
├── agent/
│   ├── persona.md
│   └── knowledge/
│       └── security-basics.md
├── skills/
│   └── vulnerability-analysis/
│       ├── SKILL.md
│       └── README.md
└── examples/
    ├── app.py            # vulnerável de propósito (teste)
    └── app_corrigido.py  # versão corrigida
```

## Referências

- Documentação do Hermes Agent;
- OWASP Top 10 e Cheat Sheet Series;
- Documentação AWS: IAM, Amazon GuardDuty, AWS KMS e modelo de responsabilidade compartilhada;
- Materiais do Bootcamp AWS - Cibersegurança (DIO).

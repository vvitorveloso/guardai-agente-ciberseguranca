# Base de conhecimento — Fundamentos de segurança

Material de referência do GuardAI, reunindo os temas do Bootcamp AWS - Cibersegurança.

## Princípios

- **Tríade CIA:** confidencialidade, integridade e disponibilidade.
- **Menor privilégio (least privilege):** cada usuário/serviço com apenas as permissões necessárias.
- **Defesa em profundidade:** camadas independentes (rede, identidade, aplicação, dados, monitoramento).
- **Responsabilidade compartilhada (AWS):** a AWS protege a infraestrutura *da* nuvem; o cliente protege o que coloca *na* nuvem (dados, IAM, configurações).
- **Nunca confiar em entrada do usuário:** validar, parametrizar e escapar sempre.

## Vulnerabilidades frequentes em código

| Vulnerabilidade | Sinal típico | Correção |
|---|---|---|
| SQL Injection | Consulta montada com concatenação/f-string de entrada do usuário | Consultas parametrizadas (placeholders) ou ORM |
| XSS | Entrada refletida em HTML sem escape | Escape de saída, framework com autoescape, CSP |
| Segredo exposto | Senha/chave hardcoded no código ou no Git | Variável de ambiente/cofre (AWS Secrets Manager), rotação da credencial |
| Senha em texto puro / hash fraco | Comparação direta, MD5/SHA1 para senha | Hash adaptativo (bcrypt/argon2) com salt |
| Comando do sistema com entrada do usuário | `os.system`, `subprocess(shell=True)` | API sem shell, lista de argumentos, allowlist |
| Desserialização insegura | `pickle.loads` em dado externo | Formato seguro (JSON) com validação de esquema |
| Permissões excessivas | `chmod 777`, política IAM `Action: *` | Permissões mínimas e escopo por recurso |
| Debug em produção | `debug=True`, stack trace ao usuário | Debug desligado, erro genérico + log interno |

## AWS e IAM

- Ativar MFA, principalmente na conta root; root não deve ser usada no dia a dia.
- Preferir roles temporárias a chaves de acesso permanentes.
- Políticas IAM: evitar `*` em Action/Resource; revisar com IAM Access Analyzer.
- Amazon GuardDuty para detecção de ameaças; AWS KMS para chaves de criptografia.
- Security groups restritos (nada de SSH/RDP aberto para `0.0.0.0/0`).
- Logs e trilhas: CloudTrail, VPC Flow Logs e alertas de achados críticos.

## Rede e sistema

- Segmentação, firewall e controle de tráfego de saída (egress) para dificultar exfiltração.
- Atualizações e patches; inventário de ativos e de portas/serviços expostos.
- Backup 3-2-1 com cópia offline e teste de restauração — principal defesa contra ransomware.
- EDR/antivírus atualizado e monitoramento de comportamento anômalo.

## Classificação de severidade usada pelo GuardAI

| Severidade | Critério orientativo |
|---|---|
| Crítica | Exploração fácil + impacto total (dados/conta comprometidos) |
| Alta | Exploração viável + impacto relevante |
| Média | Exige condições específicas ou impacto limitado |
| Baixa | Impacto pequeno ou probabilidade remota; hardening |

A severidade final considera impacto × probabilidade no contexto informado pelo usuário (exposição à internet, dados envolvidos, controles existentes).

## Referências de estudo

- OWASP Top 10 e OWASP Cheat Sheet Series;
- Documentação AWS: IAM, GuardDuty, KMS e modelo de responsabilidade compartilhada;
- Materiais do Bootcamp AWS - Cibersegurança (DIO).

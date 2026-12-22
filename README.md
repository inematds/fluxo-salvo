# Fluxo salvo

**[Português](README.md) · [English](README.en.md) · [Español](README.es.md)**

[![Fluxo salvo](guia/assets/banner.jpg)](https://inematds.github.io/fluxo-salvo/guia/)


## O que é

Você pode aproveitar os passos que já deram certo quando pede a mesma tarefa à IA. O Fluxo salvo é um kit para quem usa agentes de programação e quer transformar rotinas repetidas em instruções reutilizáveis. Ele lê os registros no seu computador, encontra sequências que apareceram em sessões diferentes e mostra o que pode virar uma skill. Você escolhe se quer salvar a proposta. Para usar, basta ter Python 3.10 ou mais recente e uma pasta de registros ou os exemplos do kit.

[Guia e Roadmap](https://inematds.github.io/fluxo-salvo/guia/) · [Construir do zero (Playbook)](PLAYBOOK.md) · [Kit](fluxo_salvo.py)

🎬 Vídeo (45 s): [Guarde o jeito que funcionou](https://www.youtube.com/watch?v=TvIovyDFbcM)

As três visões estão disponíveis. O Roadmap está no guia, o Playbook descreve a construção e o Kit traz o leitor e os testes.

> Rode o Fluxo salvo com os exemplos do projeto e mostre a sequência proposta. Explique por que cada passo entrou. Pare na prévia e espere minha escolha antes de exportar.

---

## Instalação técnica

Python 3.10 ou superior e Git para clonar. O kit usa a biblioteca padrão e funciona localmente. Na prévia ele escreve somente no terminal. As pastas de registros dependem da configuração.

## O processo, do início ao fim

| Passo | Comando | Quem |
|---|---|---|
| 1. Baixar | `git clone https://github.com/inematds/fluxo-salvo && cd fluxo-salvo` | Você |
| 2. Conferir | `python3 -m unittest discover -s testes` | Script |
| 3. Ver a prévia sintética | `python3 fluxo_salvo.py exemplos` | Script |
| 4. Medir os seus logs | `python3 fluxo_salvo.py ~/.claude/projects --limite-arquivos 40 --agregado` | Script |
| 5. Ver propostas locais | `python3 fluxo_salvo.py ~/.claude/projects --limite-arquivos 40` | Você |
| 6. Aprovar a proposta do exemplo | `mkdir -p resultado && python3 fluxo_salvo.py exemplos --aprovar buscar,ler,diff --saida resultado/SKILL.md` | Você |

Pode passar várias pastas. Para incluir Codex, acrescente a pasta de sessões configurada na sua instalação, como `~/.codex/sessions`. A flag `--min-sessoes` aumenta o mínimo de sessões independentes.

### O que aparece na prévia

A sequência sintética `buscar,ler,diff` aparece em três sessões. As descrições indicam o que fazer em cada operação. Para exportar, informe os rótulos na ordem exata. A saída é uma skill de invocação manual. Se o destino já existir, o programa preserva o arquivo anterior. Antes de instalar a skill, adapte o texto à sua rotina e confira as permissões da tarefa.

### O que foi medido

Em 20/12/2026, nesta máquina, sete testes passaram. A amostra combinada leu 40 arquivos JSONL, identificou 35 sessões distintas e retornou uma proposta. A medição usou `--agregado` e `--limite-arquivos 40`. Os dados sintéticos são independentes dessa amostra.

### Limites

- Detecta padrões de até seis operações de desenvolvimento reconhecidas por turno. Operações sucessivas da mesma categoria viram uma só. Duas rotinas distintas podem ter a mesma sequência de categorias.
- Relaciona chamadas e resultados pelos identificadores. Um resultado de ferramenta indica que a operação terminou, com validação humana ainda necessária.
- Ignora chamadas falhas. Resultados incertos e operações sem categoria separam a sequência. Se detecta uma reversão bem-sucedida, descarta o turno dela e os turnos de edição anteriores da mesma sessão. Reversões feitas por texto livre ou fora dos registros exigem revisão manual.
- A prévia e a skill usam descrições fixas em português. Argumentos, caminhos, comandos completos, textos e saídas do histórico ficam fora.

Grátis no [inema.club](https://inema.club), direto na internet.

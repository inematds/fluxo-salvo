# Playbook do Fluxo salvo

Você vai construir um leitor local que converte repetições encontradas nos registros de agentes em propostas de procedimento. Uma decisão sua libera a exportação para um arquivo de skill.

```text
Registros JSONL → chamada + resultado → sequência por turno
                  → contagem por sessão → prévia → aprovação → SKILL.md
```

## Antes de começar

Use Python 3.10+ e Git. O kit passou pelos testes em Linux em 20/12/2026. O código não precisa de conta, chave, serviço pago ou biblioteca de terceiros.

## Árvore de arquivos

```text
fluxo-salvo/
├── fluxo_salvo.py       # leitores, contagem e prévia/exportação
├── exemplos/            # duas sessões Claude e uma Codex inventadas
├── testes/test_fluxo.py # regressões de leitura, repetição e aprovação
├── README.md            # uso e limites
└── guia/                # Roadmap
```

## 1. Prepare a pasta

**Você.** Em uma pasta nova, baixe o leitor e a bancada.

```bash
git clone https://github.com/inematds/fluxo-salvo
cd fluxo-salvo
python3 -m py_compile fluxo_salvo.py
```

**Conferência:** o comando encerra com código zero.

## 2. Construa os leitores

**Você ou seu agente.** Em [fluxo_salvo.py](fluxo_salvo.py), adapte `eventos` para cada origem. Guarde a chamada pela chave do registro e atualize seu estado quando chegar o resultado. Em `ler`, preserve os limites dos turnos.

> Com base nos exemplos JSONL, converta registros para eventos de chamada, resultado e início de turno. Emparelhe pelo identificador. Trate falha e resultado incompleto como estados distintos. Produza somente categorias de desenvolvimento predefinidas. Inclua um teste sintético de cada formato novo.

**Conferência:** `python3 -m unittest discover -s testes` passa e o exemplo incompleto continua incerto.

## 3. Conte sessões e monte a prévia

**Você ou seu agente.** Em `descobrir`, forme sequências dentro do turno, descarte reversões identificadas e acumule um conjunto de sessões por sequência. Use somente um identificador por sessão mesmo que o arquivo seja copiado.

> A partir dos eventos emparelhados, descubra sequências de duas a seis etapas com resultado observado em pelo menos duas sessões. Separe a sequência se uma etapa ficar sem evidência suficiente. Cubra o caso de uma sessão copiada. Mostre os passos antes de gravar.

**Conferência:** `python3 fluxo_salvo.py exemplos` exibe `buscar,ler,diff (3 sessões)`.

## 4. Exporte com aprovação

**Você.** Revise a descrição e autorize a sequência exata exibida.

```bash
mkdir -p resultado
python3 fluxo_salvo.py exemplos --aprovar buscar,ler,diff --saida resultado/SKILL.md
```

**Conferência:** aparece `SKILL.md criada`. A segunda tentativa no mesmo destino falha e mantém o arquivo existente.

## Operação e ajustes

A operação é manual. Para um relatório sem passos, use `python3 fluxo_salvo.py exemplos --agregado`. Ele imprime contagens e pode ser usado em um agendamento seu. O kit não inicia serviços.

Se a prévia vier vazia, confira se a pasta tem JSONL e teste com `exemplos`. Se um formato novo não for reconhecido, adicione primeiro uma amostra inventada e um teste. Para reconhecer outra operação, ajuste o catálogo em uma cópia local e mantenha a revisão de parâmetros antes de instalar a skill.

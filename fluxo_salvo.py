"""Descobre rotinas a partir de resultados registrados e exporta só com aprovação."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import re
import shlex


ACOES = {
    "buscar": "Localize no projeto os arquivos ligados à tarefa.",
    "ler": "Leia os arquivos relevantes e confirme o comportamento atual.",
    "editar": "Faça a alteração acordada nos arquivos pertinentes.",
    "estado": "Confira o estado do repositório e preserve as alterações existentes.",
    "diff": "Leia a diferença antes de encerrar e confira o escopo da mudança.",
    "testar": "Rode os testes pertinentes da forma indicada pelo projeto e confira o resultado.",
}
FERRAMENTAS = {"Glob": "buscar", "Grep": "buscar", "Read": "ler", "Edit": "editar",
               "MultiEdit": "editar", "Write": "editar", "apply_patch": "editar",
               "Rg": "buscar"}
REVERTE = re.compile(r"^(?:git\s+(?:restore|revert|reset|checkout\s+--)(?:\s|$)|undo\b)")
SAIDA = re.compile(r"(?m)^(?:Process exited with code |Exit code: )(-?\d+)\s*$")


@dataclass
class Chamada:
    acao: str | None
    estado: str = "incerto"


def comando(texto):
    """Identifica apenas operações de desenvolvimento, com parâmetros descartados."""
    if not isinstance(texto, str):
        return None
    if REVERTE.match(texto.strip()):
        return "reversao"
    if any(c in texto for c in "\n;&|><`$"):
        return None
    try:
        partes = shlex.split(texto)
    except ValueError:
        return None
    p = tuple(partes)
    if p[:2] == ("git", "status"):
        return "estado"
    if p[:2] == ("git", "diff"):
        return "diff"
    if p[:2] in {("npm", "test"), ("cargo", "test"), ("go", "test")}:
        return "testar"
    if p and (p[0] in {"pytest", "vitest"} or
              p[:3] in {("python", "-m", "unittest"), ("python3", "-m", "unittest"),
                        ("python", "-m", "pytest"), ("python3", "-m", "pytest")}):
        return "testar"
    if p and p[0] in {"rg", "grep", "find"}:
        return "buscar"
    if p and p[0] in {"cat", "head", "tail"}:
        return "ler"
    return None


def acao(nome, args):
    if nome in FERRAMENTAS:
        return FERRAMENTAS[nome]
    if nome in {"Bash", "exec_command"}:
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except ValueError:
                return None
        if isinstance(args, dict):
            return comando(args.get("command", args.get("cmd")))
    return None


def texto_resultado(saida):
    if isinstance(saida, str):
        return saida
    if isinstance(saida, list):
        return "\n".join(str(p.get("text", "")) for p in saida if isinstance(p, dict))
    return ""


def eventos(registro):
    """Converte os eventos de cada runtime no mesmo contrato interno."""
    tipo = registro.get("type")
    if tipo in {"assistant", "user"} and not registro.get("isSidechain"):
        msg = registro.get("message")
        conteudo = msg.get("content") if isinstance(msg, dict) else None
        if tipo == "user" and isinstance(conteudo, str):
            yield "turno", None, None
        if isinstance(conteudo, list):
            if tipo == "user" and any(isinstance(b, dict) and b.get("type") == "text"
                                      for b in conteudo) and not any(
                    isinstance(b, dict) and b.get("type") == "tool_result" for b in conteudo):
                yield "turno", None, None
            for bloco in conteudo:
                if not isinstance(bloco, dict):
                    continue
                if bloco.get("type") == "tool_use" and tipo == "assistant":
                    yield "chamada", bloco.get("id"), acao(bloco.get("name"), bloco.get("input"))
                if bloco.get("type") == "tool_result" and tipo == "user":
                    status = bloco.get("status")
                    erro = bloco.get("is_error")
                    estado = ("falhou" if erro is True else "incerto" if status in ("pending", "incomplete")
                              else "ok" if erro is None or erro is False else "incerto")
                    yield "resultado", bloco.get("tool_use_id"), estado
        return

    dado = registro.get("payload")
    if not isinstance(dado, dict):
        return
    classe = dado.get("type")
    if tipo == "event_msg" and classe in {"task_started", "turn_aborted"}:
        yield "turno", None, None
    if tipo == "event_msg" and classe == "item_completed":
        item = dado.get("item")
        if isinstance(item, dict) and item.get("type") in {"CommandExecution", "command_execution"}:
            cmd = item.get("command")
            if isinstance(cmd, list) and cmd[:2] in (["/bin/bash", "-c"], ["/bin/bash", "-lc"]):
                cmd = cmd[2] if len(cmd) == 3 else None
            ident = item.get("id")
            label = comando(cmd)
            if item.get("exit_code") is None:
                estado = "incerto"
            else:
                estado = "ok" if item["exit_code"] == 0 else "falhou"
            yield "execucao", ident, (label, estado)
    if tipo != "response_item":
        return
    if classe in {"function_call", "custom_tool_call"}:
        nome = dado.get("name")
        if nome != "exec":  # este wrapper tem os comandos reais em CommandExecution
            yield "chamada", dado.get("call_id"), acao(nome, dado.get("arguments"))
    if classe in {"function_call_output", "custom_tool_call_output"}:
        saida = dado.get("output")
        codigo = SAIDA.search(texto_resultado(saida))
        estado = "incerto"
        if dado.get("success") is False or (codigo and int(codigo[1]) != 0):
            estado = "falhou"
        elif dado.get("success") is True or codigo:
            estado = "ok"
        yield "resultado", dado.get("call_id"), estado


def ler(arquivo, contagens):
    turnos = [[]]
    chamadas = {}
    sessao = None
    for linha in arquivo:
        try:
            dado = json.loads(linha)
        except ValueError:
            contagens["linhas_invalidas"] += 1
            continue
        if not isinstance(dado, dict):
            contagens["linhas_invalidas"] += 1
            continue
        payload = dado.get("payload")
        if dado.get("type") == "session_meta" and isinstance(payload, dict):
            sessao = sessao or payload.get("id")
        sessao = sessao or dado.get("sessionId")
        for tipo, ident, valor in eventos(dado):
            if tipo == "turno":
                if turnos[-1]:
                    turnos.append([])
                continue
            if not isinstance(ident, str) or not ident:
                continue
            if tipo in {"chamada", "execucao"}:
                if ident in chamadas:
                    if tipo == "execucao":
                        chamadas[ident].estado = valor[1]
                    continue
                passo = Chamada(valor) if tipo == "chamada" else Chamada(*valor)
                chamadas[ident] = passo
                turnos[-1].append(passo)
            elif ident in chamadas and chamadas[ident].estado != "falhou":
                if valor != "incerto":
                    chamadas[ident].estado = valor
    return sessao if isinstance(sessao, str) else None, turnos


def descobrir(pastas, minimo=2, limite=None):
    cont = Counter()
    achados = defaultdict(set)
    sessoes = set()
    arquivos = set()
    for pasta in pastas:
        arquivos.update(p for p in pasta.rglob("*.jsonl") if p.is_file() and not p.is_symlink())
    ordem = sorted(arquivos)
    if limite is not None:
        ordem = sorted(ordem, key=lambda p: p.stat().st_mtime, reverse=True)[:limite]
    for caminho in ordem:
        try:
            with caminho.open(encoding="utf-8", errors="replace") as arq:
                id_sessao, turnos = ler(arq, cont)
        except OSError:
            cont["arquivos_ilegíveis"] += 1
            continue
        cont["arquivos_lidos"] += 1
        sessao = id_sessao or caminho.resolve()
        sessoes.add(sessao)
        # A reversão pode estar em uma solicitação posterior. Sem alvos confiáveis,
        # descarte também os turnos de edição anteriores nesse mesmo histórico.
        reversoes = {i for i, turno in enumerate(turnos)
                     if any(p.acao == "reversao" and p.estado == "ok" for p in turno)}
        ultima_reversao = max(reversoes, default=-1)
        cont["turnos_com_reversao"] += len(reversoes)
        for i, turno in enumerate(turnos):
            editou = any(p.acao == "editar" and p.estado == "ok" for p in turno)
            if i in reversoes or (editou and i < ultima_reversao):
                cont.update(f"passos_{p.estado}" for p in turno if p.acao in ACOES)
                continue
            bloco = []
            for passo in turno:
                if passo.acao in ACOES:
                    cont[f"passos_{passo.estado}"] += 1
                if passo.estado == "falhou":
                    continue
                if passo.estado != "ok" or passo.acao not in ACOES:
                    bloco.clear()
                    continue
                if bloco and bloco[-1] == passo.acao:
                    continue
                bloco.append(passo.acao)
                for n in range(2, min(6, len(bloco)) + 1):
                    achados[tuple(bloco[-n:])].add(sessao)
    ordem = sorted(achados, key=lambda f: (-len(achados[f]), -len(f), f))
    propostos = []
    for fluxo in ordem:
        if len(achados[fluxo]) < minimo:
            break
        if any(achados[fluxo] == achados[maior] and
               any(maior[i:i + len(fluxo)] == fluxo for i in range(len(maior) - len(fluxo) + 1))
               for maior in propostos):
            continue
        propostos.append(fluxo)
    cont["sessoes"] = len(sessoes)
    cont["propostas"] = len(propostos)
    relatorio = {chave: cont[chave] for chave in (
        "arquivos_lidos", "arquivos_ilegíveis", "linhas_invalidas", "sessoes",
        "passos_ok", "passos_falhou", "passos_incerto", "turnos_com_reversao", "propostas")}
    return relatorio, [(f, len(achados[f])) for f in propostos]


def skill(nome, fluxo):
    partes = [
        "---", f"name: {nome}", "description: Rotina de desenvolvimento aprovada para uso manual.",
        "disable-model-invocation: true", "---", "", f"# {nome}", "",
        "Use esta lista com a tarefa e o repositório indicados pela pessoa.",
        "Confirme os parâmetros e as permissões da tarefa antes de agir.", "",
    ]
    partes.extend(f"{i}. {ACOES[passo]}" for i, passo in enumerate(fluxo, 1))
    return "\n".join(partes) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pastas", nargs="+", type=Path)
    parser.add_argument("--min-sessoes", type=int, default=2)
    parser.add_argument("--limite-arquivos", type=int)
    parser.add_argument("--agregado", action="store_true")
    parser.add_argument("--aprovar", metavar="SEQUÊNCIA", help="Sequência exata exibida na prévia")
    parser.add_argument("--saida", type=Path, help="Novo arquivo SKILL.md, em uma pasta existente")
    args = parser.parse_args()
    if any(not p.is_dir() for p in args.pastas):
        parser.error("indique pastas existentes de logs JSONL")
    if args.min_sessoes < 2 or (args.limite_arquivos is not None and args.limite_arquivos < 1):
        parser.error("mínimo de duas sessões e limite de arquivos positivo")
    if bool(args.aprovar) != bool(args.saida) or (args.agregado and args.aprovar):
        parser.error("para salvar, informe --aprovar SEQUÊNCIA e --saida junto, sem --agregado")
    dados, fluxos = descobrir(args.pastas, args.min_sessoes, args.limite_arquivos)
    if not dados["arquivos_lidos"]:
        parser.error("nenhum arquivo JSONL foi lido")
    if args.agregado:
        print(json.dumps(dados, ensure_ascii=False, indent=2))
        return
    if not args.aprovar:
        print(json.dumps(dados, ensure_ascii=False, indent=2))
        for fluxo, sessoes in fluxos:
            print(f"\n{','.join(fluxo)} ({sessoes} sessões)")
            for i, passo in enumerate(fluxo, 1):
                print(f"  {i}. {ACOES[passo]}")
        return
    fluxo = tuple(args.aprovar.split(","))
    if fluxo not in dict(fluxos):
        parser.error("a sequência aprovada precisa constar na prévia atual")
    if args.saida.name != "SKILL.md" or not args.saida.parent.is_dir():
        parser.error("use um novo SKILL.md em uma pasta já existente")
    nome = "-".join(fluxo)
    try:
        with args.saida.open("x", encoding="utf-8") as arquivo:
            arquivo.write(skill(nome, fluxo))
    except OSError:
        parser.error("não foi possível criar SKILL.md. Confira a pasta e se o arquivo já existe")
    print("SKILL.md criada")


if __name__ == "__main__":
    main()

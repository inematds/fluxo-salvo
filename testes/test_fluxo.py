import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import fluxo_salvo as fs
from collections import Counter


RAIZ = Path(__file__).resolve().parents[1]


class Descoberta(unittest.TestCase):
    def test_exemplos_tres_sessoes(self):
        agg, fluxos = fs.descobrir([RAIZ / "exemplos"])
        self.assertEqual(agg["sessoes"], 3)
        self.assertEqual(agg["passos_falhou"], 2)
        self.assertEqual(agg["turnos_com_reversao"], 1)
        self.assertEqual(fluxos, [(("buscar", "ler", "diff"), 3)])

    def test_copia_nao_conta_como_sessao_independente(self):
        with tempfile.TemporaryDirectory() as pasta:
            p = Path(pasta)
            for nome in ("a", "b"):
                shutil.copyfile(RAIZ / "exemplos/claude-a.jsonl", p / f"{nome}.jsonl")
            agg, fluxos = fs.descobrir([p])
            self.assertEqual((agg["sessoes"], fluxos), (1, []))

    def test_resultado_incompleto_e_linha_invalida(self):
        chamada = {"type": "response_item", "payload": {"type": "function_call",
                    "name": "exec_command", "call_id": "1", "arguments": '{"cmd":"git status"}'}}
        saida = {"type": "response_item", "payload": {"type": "function_call_output",
                  "call_id": "1", "output": "Process running with session ID 5"}}
        cont = Counter()
        _, turnos = fs.ler(io.StringIO("não-JSON\n" + json.dumps(chamada) + "\n" + json.dumps(saida)), cont)
        self.assertEqual(cont["linhas_invalidas"], 1)
        self.assertEqual(turnos[0], [fs.Chamada("estado", "incerto")])

    def test_reversao_do_turno_anterior(self):
        def item(i, command):
            payload = {"type": "item_completed", "item": {"type": "CommandExecution",
                       "id": str(i), "command": command, "exit_code": 0}}
            return {"type": "event_msg", "payload": payload}

        def patch(i, classe):
            payload = {"type": classe, "call_id": str(i), "name": "apply_patch", "success": True}
            return {"type": "response_item", "payload": payload}

        with tempfile.TemporaryDirectory() as pasta:
            p = Path(pasta)
            eventos = [patch(1, "custom_tool_call"), patch(1, "custom_tool_call_output"),
                       item(2, "pytest"), {"type": "event_msg", "payload": {"type": "task_started"}},
                       item(3, "git checkout -- exemplo.py")]
            for i in range(2):
                (p / f"{i}.jsonl").write_text("\n".join(map(json.dumps, eventos)))
            agg, fluxos = fs.descobrir([p])
            self.assertEqual(agg["turnos_com_reversao"], 2)
            self.assertEqual(fluxos, [])

    def test_comandos_compostos_e_chaves_nao_viram_passos(self):
        self.assertIsNone(fs.comando("rg termo && env"))
        self.assertIsNone(fs.comando("curl https://example.test"))
        self.assertEqual(fs.comando("rg texto-secreto"), "buscar")
        self.assertNotIn("texto-secreto", fs.skill("buscar-ler", ("buscar", "ler")))


class LinhaDeComando(unittest.TestCase):
    def executar(self, *args):
        return subprocess.run([sys.executable, str(RAIZ / "fluxo_salvo.py"),
                               str(RAIZ / "exemplos"), *args],
                              capture_output=True, text=True)

    def test_agregado_sem_passos(self):
        r = self.executar("--agregado")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["propostas"], 1)
        self.assertNotIn("buscar", r.stdout)

    def test_exportacao_exige_sequencia_e_nao_sobrescreve(self):
        with tempfile.TemporaryDirectory() as pasta:
            saida = Path(pasta) / "SKILL.md"
            self.assertNotEqual(self.executar("--saida", str(saida)).returncode, 0)
            self.assertFalse(saida.exists())
            self.assertNotEqual(self.executar("--aprovar", "inválido", "--saida", str(saida)).returncode, 0)
            self.assertFalse(saida.exists())
            args = ("--aprovar", "buscar,ler,diff", "--saida", str(saida))
            r = self.executar(*args)
            self.assertEqual(r.returncode, 0, r.stderr)
            texto = saida.read_text()
            self.assertIn("disable-model-invocation: true", texto)
            self.assertNotEqual(self.executar(*args).returncode, 0)
            self.assertEqual(saida.read_text(), texto)


if __name__ == "__main__":
    unittest.main()

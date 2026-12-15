"""Comprobación AST de SQL dinámico enviado a execute en Python."""
import ast
import re

from .taxonomy import TYPES, SEVERITY_JUSTIFICATION

SQL = re.compile(r"\b(SELECT\s+.+?\s+FROM|INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM)\b", re.I | re.S)


def python_sql_findings(text, service, path, standards):
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []
    findings = []

    class Check(ast.NodeVisitor):
        def __init__(self):
            self.values = {}

        def value(self, node):
            if isinstance(node, ast.Constant):
                return isinstance(node.value, str) and bool(SQL.search(node.value)), False
            if isinstance(node, ast.Name):
                return self.values.get(node.id, (False, True))
            if isinstance(node, ast.BinOp):
                a, b = self.value(node.left), self.value(node.right)
                return a[0] or b[0], a[1] or b[1]
            if isinstance(node, ast.JoinedStr):
                literal = "".join(str(part.value) if isinstance(part, ast.Constant) else "?" for part in node.values)
                dynamic = any(isinstance(part, ast.FormattedValue) and self.value(part.value)[1] for part in node.values)
                return bool(SQL.search(literal)), dynamic
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "format":
                base = self.value(node.func.value)
                args = [self.value(arg) for arg in node.args] + [self.value(arg.value) for arg in node.keywords]
                return base[0], base[1] or any(value[1] for value in args)
            return False, True

        def visit_FunctionDef(self, node):
            outer = self.values
            self.values = {**outer, **{arg.arg: (False, True) for arg in
                           node.args.posonlyargs + node.args.args + node.args.kwonlyargs}}
            for statement in node.body:
                self.visit(statement)
            self.values = outer

        visit_AsyncFunctionDef = visit_FunctionDef

        def visit_Assign(self, node):
            self.visit(node.value)
            value = self.value(node.value)
            for target in node.targets:
                if isinstance(target, ast.Name):
                    self.values[target.id] = value

        def visit_AnnAssign(self, node):
            if node.value is not None:
                self.visit(node.value)
                if isinstance(node.target, ast.Name):
                    self.values[node.target.id] = self.value(node.value)

        def visit_Call(self, node):
            if isinstance(node.func, ast.Attribute) and node.func.attr in {"execute", "executemany"} and node.args:
                sql, dynamic = self.value(node.args[0])
                if sql and dynamic:
                    rule = TYPES["sqli"]
                    findings.append(dict(
                        servicio=service, archivo=path, lenguaje="python", linea=node.lineno,
                        rango=[node.lineno, node.end_lineno], descripcion=rule["name"], cwe=rule["cwe"],
                        evidencia="SQL construido con valores variables y enviado a execute; contenido omitido",
                        owasp_top10_2025=rule["a25"] if "owasp2025" in standards else [],
                        owasp_api_2023=[], confianza=1.0, severidad=rule["severity"],
                        origen_categoria="AST Python: SQL dinámico en execute", detector="python-ast-sqli",
                        severidad_justificacion=SEVERITY_JUSTIFICATION[rule["severity"]],
                        recomendacion=rule["recommendation"], tipo_hallazgo="potencial", estado="Requiere verificación"))
            self.generic_visit(node)

    Check().visit(tree)
    return findings

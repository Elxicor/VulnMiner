"""Muestras controladas C/C++ con familias compartidas entre variantes seguras e inseguras."""
from .taxonomy import TYPES, labels_for

# Cuerpos de funciones para análisis estático; no se ejecutan durante el entrenamiento.
PAIRS = [
    ("cmdi", "shell", 'return system(input);', 'return printf("%s", input);'),
    ("cmdi", "pipe", 'FILE *f = popen(input, "r");\nif (f) pclose(f);\nreturn 0;',
     'fputs(input, stdout);\nreturn fflush(stdout);'),
    ("cmdi", "command", 'char command[512];\nsnprintf(command, sizeof(command), "echo %s", input);\nreturn system(command);',
     'char *args[] = {(char *)"/usr/bin/printf", (char *)"%s", (char *)input, NULL};\nreturn execv(args[0], args);'),
    ("sqli", "select", 'char sql[1024];\nsnprintf(sql, sizeof(sql), "SELECT id FROM users WHERE name = \'%s\'", input);\nreturn sqlite3_exec(db, sql, NULL, NULL, NULL);',
     'sqlite3_stmt *stmt = NULL;\nif (sqlite3_prepare_v2(db, "SELECT id FROM users WHERE name = ?", -1, &stmt, NULL) != SQLITE_OK) return -1;\nsqlite3_bind_text(stmt, 1, input, -1, SQLITE_TRANSIENT);\nint status = sqlite3_step(stmt);\nsqlite3_finalize(stmt);\nreturn status;'),
    ("sqli", "delete", 'char sql[1024];\nsnprintf(sql, sizeof(sql), "DELETE FROM users WHERE name = \'%s\'", input);\nreturn sqlite3_exec(db, sql, NULL, NULL, NULL);',
     'sqlite3_stmt *stmt = NULL;\nif (sqlite3_prepare_v2(db, "DELETE FROM users WHERE name = ?", -1, &stmt, NULL) != SQLITE_OK) return -1;\nsqlite3_bind_text(stmt, 1, input, -1, SQLITE_TRANSIENT);\nint status = sqlite3_step(stmt);\nsqlite3_finalize(stmt);\nreturn status;'),
    ("logsecret", "password", 'fprintf(stderr, "password=%s\\n", input);\nreturn 0;',
     '(void)input;\nfprintf(stderr, "login attempted\\n");\nreturn 0;'),
    ("logsecret", "token", 'printf("Authorization token: %s\\n", input);\nreturn 0;',
     '(void)input;\nputs("authorization checked");\nreturn 0;'),
    ("weakhash", "md5", 'MD5((const unsigned char *)input, strlen(input), output);\nreturn 0;',
     'SHA256((const unsigned char *)input, strlen(input), output);\nreturn 0;'),
    ("weakhash", "sha1", 'SHA1((const unsigned char *)input, strlen(input), output);\nreturn 0;',
     'SHA512((const unsigned char *)input, strlen(input), output);\nreturn 0;'),
]


def generate():
    rows = []
    for kind, family, unsafe, safe in PAIRS:
        for language, extension in (("c", "c"), ("cpp", "cpp")):
            for variant in range(12):
                for vulnerable, body in ((1, unsafe), (0, safe)):
                    args = 'sqlite3 *db, const char *input' if kind == "sqli" else 'const char *input'
                    if kind == "weakhash":
                        args += ', unsigned char *output'
                    name = f"process_{family}_{variant}"
                    code = f"int {name}({args}) {{\n" + "\n".join("    " + line for line in body.splitlines()) + "\n}"
                    if language == "cpp":
                        code = "namespace service {\n" + code + "\n}"
                    identifier = f"native-{kind}-{family}-{language}-{variant}-{vulnerable}"
                    rows.append(dict(id=identifier, project=f"native-{variant}", source="synthetic-native-controlled",
                                     language=language, file_kind="code", filename=f"src/{name}.{extension}", code=code,
                                     vulnerable=vulnerable, vuln_type=kind if vulnerable else "safe",
                                     cwe=TYPES[kind]["cwe"] if vulnerable else "", labels="|".join(labels_for(kind)) if vulnerable else "",
                                     template_id=f"native/{kind}/{family}", split="grouped-at-training"))
    return rows

from vulnminer.policy import DEFAULT, decide


def report(*severities):
    return {
        "archivos_analizados": 1,
        "microservicios": [{"unidades": 1}],
        "hallazgos": [{"severidad": severity} for severity in severities],
    }


def test_policy_blocks_high_and_marks_each_finding():
    result = report("Alta", "Baja")
    assert decide(result, DEFAULT) == ("BLOCKED", 1)
    assert [item["bloqueante"] for item in result["hallazgos"]] == [True, False]
    assert result["hallazgos_bloqueantes"] == 1


def test_policy_rejects_unknown_or_missing_severity():
    for severity in ("Desconocida", "alta", None):
        assert decide(report(severity), DEFAULT) == ("ERROR", 2)
    result = report()
    result["hallazgos"].append({})
    assert decide(result, DEFAULT) == ("ERROR", 2)


def test_policy_rejects_insufficient_coverage():
    result = report()
    result["archivos_analizados"] = 0
    assert decide(result, DEFAULT) == ("ERROR", 2)
    result["archivos_analizados"] = 1
    result["microservicios"] = []
    assert decide(result, DEFAULT) == ("ERROR", 2)


def test_policy_passes_low_severity():
    result = report("Baja")
    assert decide(result, DEFAULT) == ("PASS", 0)
    assert result["hallazgos_bloqueantes"] == 0

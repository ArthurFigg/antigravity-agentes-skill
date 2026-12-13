import pytest

from scripts import conferir_relatorio as cr

ROTINA = """texto
```
HORA_UTC: <hora>
PUSH: <sim|nao> - <hash>
```
"""


def test_campos_vem_do_ultimo_bloco_da_rotina():
    assert cr.campos_da_rotina(ROTINA) == ["HORA_UTC", "PUSH"]


def test_rotina_sem_bloco_da_erro():
    with pytest.raises(ValueError):
        cr.campos_da_rotina("sem bloco nenhum")


def test_relatorio_completo_nao_tem_problema():
    valores = cr.valores_do_relatorio("HORA_UTC: 2026-12-13\nPUSH: sim - abc")
    assert cr.campos_com_problema(["HORA_UTC", "PUSH"], valores) == []


def test_campo_faltando_e_apontado():
    valores = cr.valores_do_relatorio("HORA_UTC: 2026-12-13")
    assert cr.campos_com_problema(["HORA_UTC", "PUSH"], valores) == ["PUSH: faltando"]


def test_campo_com_molde_sem_preencher_e_apontado():
    valores = cr.valores_do_relatorio("PUSH: <sim|nao>")
    assert cr.campos_com_problema(["PUSH"], valores) == ["PUSH: vazio ou sem preencher"]

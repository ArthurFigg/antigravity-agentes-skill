import pytest

from scripts import agente_vivo as av


def test_lista_ignora_comentario_e_linha_vazia():
    assert av.ler_lista("# nada\n\n") == []


def test_lista_le_nome_branch_e_horas():
    assert av.ler_lista("noturna agente/noturna 26 # diária") == [
        av.Agente("noturna", "agente/noturna", 26.0)
    ]


def test_lista_com_linha_torta_da_erro():
    with pytest.raises(ValueError):
        av.ler_lista("so-um-campo")


def test_idade_em_horas_calcula_a_diferenca():
    assert av.idade_em_horas(0, 7200) == 2


def test_sem_commit_conta_como_atrasado():
    assert av.esta_atrasado(None, 26) is True


def test_dentro_do_limite_esta_em_dia():
    assert av.esta_atrasado(25.9, 26) is False


def test_acima_do_limite_esta_atrasado():
    assert av.esta_atrasado(26.1, 26) is True

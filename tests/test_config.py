import config


def test_chemins_partent_de_la_racine():
    assert config.DOSSIER_AO.is_relative_to(config.RACINE)
    assert config.DOSSIER_PROCESSED.is_relative_to(config.RACINE)


def test_chevauchement_plus_petit_que_chunk():
    assert 0 <= config.CHEVAUCHEMENT < config.TAILLE_CHUNK

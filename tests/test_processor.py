"""A mescla dos arquivos brutos, com planilhas sintéticas."""
import os

import pandas as pd

from core import processor


def test_o_download_mais_novo_vence(monkeypatch, tmp_path):
    raw, processed = tmp_path / "raw", tmp_path / "processed"
    raw.mkdir()
    processed.mkdir()
    for nome, situacao, quando in (("SSA-2024-2024.xls", "nova", 2000), ("SSA-2000-2026.xls", "velha", 1000)):
        df = pd.DataFrame([{"Publicação": "Artigo", "Ano": 2024, "Servidor": "Fulana", "Tipo": "T",
                            "Situação": situacao}])
        with pd.ExcelWriter(raw / nome, engine="openpyxl") as w:
            df.to_excel(w, index=False)
        os.utime(raw / nome, (quando, quando))
    for ordem in (["SSA-2024-2024.xls", "SSA-2000-2026.xls"], ["SSA-2000-2026.xls", "SSA-2024-2024.xls"]):
        monkeypatch.setattr(processor.os, "listdir", lambda _dir, ordem=ordem: list(ordem))
        processor.process_all_raw_data(str(raw), str(processed))
        final = pd.read_excel(processed / "SSA.xlsx")
        assert list(final["Situação"]) == ["nova"]
        (processed / "SSA.xlsx").unlink()

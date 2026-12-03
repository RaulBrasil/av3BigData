import os
import re
import unicodedata
import pandas as pd
from geobr import read_municipality

with open("tabela10151ext.csv", "r", encoding="utf-8") as f_in, \
     open("temp1.csv", "w", encoding="utf-8") as f_out:
    for linha in f_in:
        f_out.write(linha.replace(",", "."))
with open("temp1.csv", "r", encoding="utf-8") as f_in, \
     open("tabela10151.csv", "w", encoding="utf-8") as f_out:
    for linha in f_in:
        f_out.write(linha.replace(";", ","))
os.remove("temp1.csv")

CSV = "tabela10151.csv"          # arquivo já com "," e "."
VARIAVEL = "Diagnosticadas"      # ou "População Total"
ANO_MALHA = 2022                 # ano da malha municipal

colunas = ["Variável", "Localidade", "Grupo de idade",
           "Total", "Branca", "Preta", "Amarela", "Parda", "Indígena"]

df_full = pd.read_csv(
    CSV, skiprows=1, header=None, names=colunas,
    index_col=False, na_values=["-"],   # "-" vira NaN de verdade (e as colunas viram float)
    encoding="utf-8-sig",
)

eh_muni = df_full["Localidade"].str.contains(r"\([A-Z]{2}\)$", na=False)

df_aut_muni_only = df_full[eh_muni]

df_map = df_aut_muni_only[
    (df_aut_muni_only["Variável"] == VARIAVEL)
    & (df_aut_muni_only["Grupo de idade"] == "Total")
][["Localidade", "Total"]].copy()


def normaliza(txt: str) -> str:
    txt = unicodedata.normalize("NFKD", txt)
    txt = "".join(c for c in txt if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", txt).strip().lower()

extr = df_map["Localidade"].str.extract(r"^(?P<nome>.*)\s\((?P<uf>[A-Z]{2})\)$")
df_map["chave"] = extr["nome"].map(normaliza) + "|" + extr["uf"]
df_map = df_map.rename(columns={"Total": "percentual"})
df_map["percentual"] = pd.to_numeric(df_map["percentual"], errors="coerce")

gdf = read_municipality(year=ANO_MALHA)   # EPSG:4674 (SIRGAS 2000)
gdf["chave"] = gdf["name_muni"].map(normaliza) + "|" + gdf["abbrev_state"]

gdf_map = gdf.merge(df_map[["chave", "Localidade", "percentual"]],
                    on="chave", how="left", validate="one_to_one")

sem_shape = df_map[~df_map["chave"].isin(gdf["chave"])]
print("Linhas da tabela sem polígono:", len(sem_shape))
print(sem_shape["Localidade"].tolist())
print("Polígonos sem valor (inclui municípios com '-' na tabela):",
      gdf_map["percentual"].isna().sum())


import matplotlib.pyplot as plt
ax = gdf_map.plot(column="percentual", scheme="quantiles", k=7, cmap="viridis", legend=True, linewidth=0.05, edgecolor="black", figsize=(10, 10),missing_kwds={"color": "lightgrey", "label": "Sem dado"})
ax.set_axis_off(); plt.savefig("mapa_municipios.png", dpi=200, bbox_inches="tight")

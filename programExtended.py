import os
import re
import unicodedata
import geopandas as gpd
import pandas as pd
from geobr import read_municipality

#Decimais são feitas com . ao invés de ,
with open("tabela10151ext.csv", "r", encoding="utf-8") as f_in, \
     open("temp1.csv", "w", encoding="utf-8") as f_out:
    for linha in f_in:
        f_out.write(linha.replace(",", "."))

#Agora que não tem virgulas, pode trocar todos os ; por virgulas, já que é necessário pro dataframe funcionar
with open("temp1.csv", "r", encoding="utf-8") as f_in, \
     open("tabela10151.csv", "w", encoding="utf-8") as f_out:
    for linha in f_in:
        f_out.write(linha.replace(";", ","))
os.remove("temp1.csv")
#os.remove("tabela10151")

df_full = pd.read_csv("tabela10151.csv")

#Tratando nulos e duplicatas
#df_full.replace("-", " ", inplace=True)
#df_full.replace(None, " ", inplace=True)
#df_full.to_csv("out.csv", index=False)

print("Total de", df_full.isna().sum().sum(), "nulos")
"""
if df_full.isna().sum().sum() > 0:
    df_full = df_full.dropna()
    print("Nulos pós-tratamento:\n", df_full.isna().sum(), "\n")
"""

print("Total de", df_full.duplicated().sum(), "duplicatas")
if df_full.duplicated().sum() > 0:
    df_full = df_full.drop_duplicates()
    print("Duplicatas pós-tratamento:", df_full.duplicated().sum(), "\n")

#Criando sub-dataframes com as regiões removidas para termos apenas estados
regioes = ["Brasil", "Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste"]
estados = ["Rondônia", "Acre", "Amazonas", "Roraima", "Pará", "Amapá", "Tocantins", "Maranhão", "Piauí", "Ceará", "Rio Grande do Norte", "Paraíba", "Pernambuco", "Alagoas",
           "Sergipe", "Bahia", "Minas Gerais", "Espírito Santo", "Rio de Janeiro", "São Paulo", "Paraná", "Santa Catarina", "Rio Grande do Sul", "Mato Grosso do Sul",
           "Mato Grosso", "Goiás", "Distrito Federal"]


#Criação do dataframe para DIAGNOSTICADOS, APENAS MUNICIPIOS (SEM REGIÃO OU ESTADO)
print(df_full.head, "\n")
df_temp1 = df_full[~df_full["Localidade"].isin(estados)]
print(df_temp1.head, "\n")
df_aut_muni_only = df_temp1[~df_full["Localidade"].isin(regioes)]
print(df_aut_muni_only.head, "\n")

CSV = "tabela10151.csv"          # arquivo já com "," e "." (saída do seu programExtended.py)
VARIAVEL = "Diagnosticadas"      # ou "População Total"
ANO_MALHA = 2022                 # ano da malha municipal (bate com o Censo 2022)


# ---------------------------------------------------------------- 1) LEITURA
# O cabeçalho do CSV tem 8 colunas ("PardaIndígena" grudado) e as linhas têm 9.
# Sem corrigir, o pandas usa a 1ª coluna como índice e desloca todos os valores
# (a coluna "Total" acabaria com os dados da "Branca"). Por isso, nomes explícitos.
colunas = ["Variável", "Localidade", "Grupo de idade",
           "Total", "Branca", "Preta", "Amarela", "Parda", "Indígena"]

df_full = pd.read_csv(
    CSV, skiprows=1, header=None, names=colunas,
    index_col=False, na_values=["-"],   # "-" vira NaN de verdade (e as colunas viram float)
    encoding="utf-8-sig",
)

# ------------------------------------------- 2) SÓ MUNICÍPIOS, SÓ "Total"
# Municípios sempre vêm como "Nome (UF)". Isso já elimina Brasil, regiões,
# estados e a linha de rodapé "Brasil. Grande Região. Unidade da Federação...".
eh_muni = df_full["Localidade"].str.contains(r"\([A-Z]{2}\)$", na=False)

df_aut_muni_only = df_full[eh_muni]

df_map = df_aut_muni_only[
    (df_aut_muni_only["Variável"] == VARIAVEL)
    & (df_aut_muni_only["Grupo de idade"] == "Total")
][["Localidade", "Total"]].copy()

# ------------------------------------------------------ 3) CHAVE DE JUNÇÃO
def normaliza(txt: str) -> str:
    txt = unicodedata.normalize("NFKD", txt)
    txt = "".join(c for c in txt if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", txt).strip().lower()

extr = df_map["Localidade"].str.extract(r"^(?P<nome>.*)\s\((?P<uf>[A-Z]{2})\)$")
df_map["chave"] = extr["nome"].map(normaliza) + "|" + extr["uf"]
df_map = df_map.rename(columns={"Total": "percentual"})
# Há uma linha de cabeçalho repetida no meio do CSV (início do bloco "Diagnosticadas"),
# o que deixa a coluna como texto. Converter garante float (e vira NaN o que não for número).
df_map["percentual"] = pd.to_numeric(df_map["percentual"], errors="coerce")

# ---------------------------------------------------------------- 4) MALHA
gdf = read_municipality(year=ANO_MALHA)   # EPSG:4674 (SIRGAS 2000)
gdf["chave"] = gdf["name_muni"].map(normaliza) + "|" + gdf["abbrev_state"]

# --------------------------------------------------------------- 5) JUNÇÃO
gdf_map = gdf.merge(df_map[["chave", "Localidade", "percentual"]],
                    on="chave", how="left", validate="one_to_one")

# Conferência: nomes que não casaram (ajuste à mão se aparecer algum)
sem_shape = df_map[~df_map["chave"].isin(gdf["chave"])]
print("Linhas da tabela sem polígono:", len(sem_shape))
print(sem_shape["Localidade"].tolist())
print("Polígonos sem valor (inclui municípios com '-' na tabela):",
      gdf_map["percentual"].isna().sum())

# --------------------------------------------------------------- 6) MAPA
# Interativo (precisa de folium e mapclassify)
"""
m = gdf_map.explore(
    column="percentual",
    scheme="quantiles", k=7,
    cmap="viridis",
    legend=True,
    tooltip=["name_muni", "abbrev_state", "percentual"],
    popup=False,
    missing_kwds={"color": "lightgrey", "label": "Sem dado"},
    style_kwds={"weight": 0.2, "color": "black"},
    tiles="CartoDB positron",
    legend_kwds={"caption": f"{VARIAVEL} – Total (%)"},
)
m.save("mapa_municipios.html")   # abre no navegador (em Jupyter, basta deixar `m` na última linha)
"""
# Versão estática (alternativa mais leve)
import matplotlib.pyplot as plt
ax = gdf_map.plot(column="percentual", scheme="quantiles", k=7, cmap="viridis", legend=True, linewidth=0.05,
                  edgecolor="black", figsize=(10, 10),missing_kwds={"color": "lightgrey", "label": "Sem dado"})
ax.set_axis_off(); plt.savefig("mapa_municipios.png", dpi=200, bbox_inches="tight")

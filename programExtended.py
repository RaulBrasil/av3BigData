import os
import pandas as pd
import matplotlib.pyplot as plt

with open("tabela10151ext.csv", "r", encoding="utf-8") as f_in, \
     open("tabela10151extS.csv", "w", encoding="utf-8") as f_out:
    for linha in f_in:
        f_out.write(linha.replace(";", ","))
df_full = pd.read_csv("tabela10151extS.csv")

#Removendo o ano por ser desnecessário
#df_full = df_full.drop("Ano", axis=1)

#Criando sub-dataframes com as regiões removidas para termos apenas estados
regioes = ["Brasil", "Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste"]
estados = ["Rondônia", "Acre", "Amazonas", "Roraima", "Pará", "Amapá", "Tocantins", "Maranhão", "Piauí", "Ceará", "Rio Grande do Norte", "Paraíba", "Pernambuco", "Alagoas",
           "Sergipe", "Bahia", "Minas Gerais", "Espírito Santo", "Rio de Janeiro", "São Paulo", "Paraná", "Santa Catarina", "Rio Grande do Sul", "Mato Grosso do Sul",
           "Mato Grosso", "Goiás", "Distrito Federal"]

#Tratando nulos e duplicatas
print("Total de", df_full.isna().sum().sum(), "nulos")
if df_full.isna().sum().sum() > 0:
    df_full = df_full.dropna()
    print("Nulos pós-tratamento:", df_full.isna().sum())
"""
print("Total de", df_full.duplicated().sum(), "duplicatas")
if df_full.duplicated().sum() > 0:
    df_full = df_full.drop_duplicates()
    print("Duplicatas pós-tratamento:", df_full.duplicated().sum())
"""
"""
count=0
for i in df_full:
    count = count+1
print(count)
"""
"""
df_no_regions = df_full[~df_full["Localidade"].isin(regioes)]
df_pop = df_no_regions[df_no_regions["Variável"] == "Total da população"]
df_aut = df_no_regions[df_no_regions["Variável"] == "Diagnosticadas"]
df_only_regions = df_full[df_full["Localidade"].isin(regioes)]
df_pop_regions = df_only_regions[df_only_regions["Variável"] == "Total da população"]
df_aut_regions = df_only_regions[df_only_regions["Variável"] == "Diagnosticadas"]
"""

#Criação do dataframe para DIAGNOSTICADOS, APENAS MUNICIPIOS (SEM REGIÃO OU ESTADO)



"""
# Criando o gráfico para apenas estados
fig, ax = plt.subplots(figsize=(16, 6))

x = range(len(df_pop))
largura = 0.4

ax.bar([i - largura/2 for i in x], df_pop["Total"], largura,
       label="Total da população", color="blue")
ax.bar([i + largura/2 for i in x], df_aut["Total"], largura,
       label="Diagnosticadas com autismo", color="red")

ax.set_xticks(list(x))
ax.set_xticklabels(df_pop["Localidade"], rotation=45, ha="right")
ax.set_ylabel("Total")
ax.set_title("Comparação da Taxa de Escolaridade entre o Total e Diagnosticadas")
ax.legend()
plt.tight_layout()
plt.show()
"""
"""
# Criando o gráfico apenas para regiões
fig, ax = plt.subplots(figsize=(16, 6))

x = range(len(df_pop_regions))
largura = 0.4

ax.bar([i - largura/2 for i in x], df_pop_regions["Total"], largura,
       label="Total da população", color="blue")
ax.bar([i + largura/2 for i in x], df_aut_regions["Total"], largura,
       label="Diagnosticadas com autismo", color="red")

ax.set_xticks(list(x))
ax.set_xticklabels(df_pop_regions["Localidade"], rotation=45, ha="right")
ax.set_ylabel("Total")
ax.set_title("Comparação da Taxa de Escolaridade entre o Total e Diagnosticadas")
ax.legend()
plt.tight_layout()
plt.show()
"""
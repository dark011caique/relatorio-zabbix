import pandas as pd

def process_file(filepath="zabbix_problems_fragmentado.xlsx", output_txt="relatorio_erros.txt"):
    try:
        # Lê a planilha
        df = pd.read_excel(filepath)

        # Verifica se as colunas necessárias existem
        if not {'Host', 'Problem'}.issubset(df.columns):
            print("A planilha precisa conter as colunas 'Host' e 'Problem'.")
            return

        # Agrupa por Host e Problem, contando quantas vezes cada erro apareceu
        grouped = df.groupby(['Host', 'Problem']).size().reset_index(name='Count')

        # Ordena por Host e depois pela contagem em ordem decrescente
        grouped = grouped.sort_values(by=['Host', 'Count'], ascending=[True, False])

        # Monta o relatório formatado
        output = ""
        for host in grouped['Host'].unique():
            output += f"{host}:\n"
            host_errors = grouped[grouped['Host'] == host]
            for _, row in host_errors.iterrows():
                output += f"    {row['Count']:3d} - {row['Problem']}\n"
            output += "\n"

        output = output.strip()

        # Salva no arquivo TXT
        with open(output_txt, "w", encoding="utf-8") as f:
            f.write(output)

        print(f"Relatório salvo em: {output_txt}")

        return output

    except Exception as e:
        print(f"Erro ao processar o arquivo: {e}")

# Executa a função
process_file()

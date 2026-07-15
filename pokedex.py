import csv
from collections import defaultdict

import requests


ARQUIVO_ENTRADA = "pokemon_base.csv"
ARQUIVO_SAIDA = "pokemon_completo.csv"
ARQUIVO_RESPOSTAS = "respostas.txt"

URL_BASE = "https://pokeapi.co/api/v2/pokemon"


def carregar_pokemons():
    pokemons = []

    with open(ARQUIVO_ENTRADA, "r", encoding="utf-8") as arquivo:
        leitor = csv.DictReader(arquivo)

        for linha in leitor:
            pokemons.append(linha)

    return pokemons


def buscar_pokemon(nome):
    url = f"{URL_BASE}/{nome.lower().strip()}"

    try:
        resposta = requests.get(url, timeout=15)

        if resposta.status_code == 404:
            print(f"Aviso: Pokémon não encontrado: {nome}")
            return None

        resposta.raise_for_status()

    except requests.RequestException as erro:
        print(f"Erro ao consultar {nome}: {erro}")
        return None

    dados = resposta.json()

    tipos = [
        item["type"]["name"]
        for item in dados["types"]
    ]

    stats = {}

    for atributo in dados["stats"]:
        nome_atributo = atributo["stat"]["name"]
        valor_atributo = atributo["base_stat"]

        stats[nome_atributo] = valor_atributo

    habilidades = [
        item["ability"]["name"]
        for item in dados["abilities"]
    ]

    total_stats = sum(stats.values())

    return {
        "id": dados["id"],
        "nome": dados["name"],
        "tipos": ", ".join(tipos),
        "hp": stats["hp"],
        "attack": stats["attack"],
        "defense": stats["defense"],
        "special_attack": stats["special-attack"],
        "special_defense": stats["special-defense"],
        "speed": stats["speed"],
        "total_stats": total_stats,
        "altura": dados["height"],
        "peso": dados["weight"],
        "habilidade": habilidades[0],
    }


def salvar_csv(lista_pokemons):
    colunas = [
        "id",
        "nome",
        "tipos",
        "hp",
        "attack",
        "defense",
        "special_attack",
        "special_defense",
        "speed",
        "total_stats",
        "altura",
        "peso",
        "habilidade",
    ]

    with open(
        ARQUIVO_SAIDA,
        "w",
        newline="",
        encoding="utf-8",
    ) as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=colunas,
        )

        escritor.writeheader()
        escritor.writerows(lista_pokemons)


def encontrar_maior_total_stats(lista_pokemons):
    return max(
        lista_pokemons,
        key=lambda pokemon: pokemon["total_stats"],
    )


def calcular_media_attack_por_tipo(lista_pokemons):
    ataques_por_tipo = defaultdict(list)

    for pokemon in lista_pokemons:
        tipos = pokemon["tipos"].split(", ")

        for tipo in tipos:
            ataques_por_tipo[tipo].append(pokemon["attack"])

    medias = {}

    for tipo, ataques in ataques_por_tipo.items():
        medias[tipo] = sum(ataques) / len(ataques)

    tipo_maior_media = max(
        medias,
        key=medias.get,
    )

    return tipo_maior_media, medias[tipo_maior_media]


def contar_pokemons_water(lista_pokemons):
    quantidade = 0

    for pokemon in lista_pokemons:
        tipos = pokemon["tipos"].split(", ")

        if "water" in tipos:
            quantidade += 1

    return quantidade


def encontrar_mais_rapidos(lista_pokemons, quantidade=5):
    ordenados = sorted(
        lista_pokemons,
        key=lambda pokemon: pokemon["speed"],
        reverse=True,
    )

    return ordenados[:quantidade]


def montar_time_dos_sonhos(lista_pokemons, quantidade=6):
    ordenados = sorted(
        lista_pokemons,
        key=lambda pokemon: pokemon["total_stats"],
        reverse=True,
    )

    return ordenados[:quantidade]


def gerar_respostas(lista_pokemons):
    maior_total = encontrar_maior_total_stats(lista_pokemons)

    tipo_maior_media, media_attack = calcular_media_attack_por_tipo(
        lista_pokemons
    )

    quantidade_water = contar_pokemons_water(lista_pokemons)

    mais_rapidos = encontrar_mais_rapidos(lista_pokemons)

    time_dos_sonhos = montar_time_dos_sonhos(lista_pokemons)

    with open(
        ARQUIVO_RESPOSTAS,
        "w",
        encoding="utf-8",
    ) as arquivo:
        arquivo.write("RESPOSTAS DO DESAFIO POKÉDEX\n")
        arquivo.write("=" * 45 + "\n\n")

        arquivo.write(
            "1. Qual Pokémon tem a maior soma total de stats?\n"
        )
        arquivo.write(
            f"{maior_total['nome'].title()} — "
            f"{maior_total['total_stats']} pontos.\n\n"
        )

        arquivo.write(
            "2. Qual tipo tem a maior média de Attack "
            "entre os Pokémon da lista?\n"
        )
        arquivo.write(
            f"{tipo_maior_media.title()} — "
            f"média de Attack: {media_attack:.2f}.\n\n"
        )

        arquivo.write(
            "3. Quantos Pokémon da lista são do tipo Water?\n"
        )
        arquivo.write(
            f"{quantidade_water} Pokémon.\n\n"
        )

        arquivo.write(
            "4. Quais são os 5 Pokémon mais rápidos?\n"
        )

        for posicao, pokemon in enumerate(mais_rapidos, start=1):
            arquivo.write(
                f"{posicao}. {pokemon['nome'].title()} — "
                f"Speed: {pokemon['speed']}\n"
            )

        arquivo.write(
            "\n5. Time dos sonhos com os 6 Pokémon "
            "de maior soma de stats:\n"
        )

        for posicao, pokemon in enumerate(time_dos_sonhos, start=1):
            arquivo.write(
                f"{posicao}. {pokemon['nome'].title()} — "
                f"Total de stats: {pokemon['total_stats']}\n"
            )


def main():
    lista_base = carregar_pokemons()
    lista_completa = []

    print("Consultando a PokeAPI...\n")

    for pokemon_base in lista_base:
        nome = pokemon_base["nome"]

        print(f"Consultando {nome}...")

        pokemon_completo = buscar_pokemon(nome)

        if pokemon_completo is not None:
            lista_completa.append(pokemon_completo)

    if not lista_completa:
        print("\nNenhum Pokémon foi processado.")
        return

    salvar_csv(lista_completa)
    gerar_respostas(lista_completa)

    print("\nProcesso concluído!")
    print(f"Pokémon processados: {len(lista_completa)}")
    print(f"Arquivo criado: {ARQUIVO_SAIDA}")
    print(f"Arquivo criado: {ARQUIVO_RESPOSTAS}")


if __name__ == "__main__":
    main()
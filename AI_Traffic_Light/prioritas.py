def tentukan_prioritas(jalur):

    if all(
        data["Total_Bobot"] == 0
        for data in jalur.values()
    ):
        return None

    prioritas = max(
        jalur,
        key=lambda nama: jalur[nama]["Total_Bobot"]
    )

    return prioritas
from analisis_kepadatan import analisis_kepadatan


def mekanisme_inferensi(jalur):

    for nama, data in jalur.items():

        total = data["Total_Bobot"]

        # Menentukan kepadatan
        kepadatan = analisis_kepadatan(total)

        # Menentukan prioritas
        if kepadatan == "Padat":
            prioritas = "Tinggi"
        else:
            prioritas = "Normal"

        # Menentukan durasi lampu
        if kepadatan == "Padat":
            durasi = 60

        elif kepadatan == "Sedang":
            durasi = 30

        else:
            durasi = 15

        # Menyimpan hasil
        data["Kepadatan"] = kepadatan
        data["Prioritas"] = prioritas
        data["Durasi"] = durasi

    return jalur
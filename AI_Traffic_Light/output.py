import cv2

from prioritas import tentukan_prioritas


def tampilkan_hasil(frame, jalur):

    prioritas = tentukan_prioritas(jalur)

    y = 30

    cv2.putText(
        frame,
        "AI TRAFFIC LIGHT - KELOMPOK 5",
        (20, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    y += 40

    for nama, data in jalur.items():

        if prioritas is None:
            status = "MERAH"

        elif nama == prioritas:
            status = "HIJAU"

        else:
            status = "MERAH"

        teks = (
            f"{nama}: {data['Total_Bobot']} | "
            f"{data['Kepadatan']} | {status}"
        )

        warna = (
            (0, 255, 0)
            if status == "HIJAU"
            else (0, 0, 255)
        )

        cv2.putText(
            frame,
            teks,
            (20, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            warna,
            2
        )

        y += 30

    if prioritas is not None:

        durasi = jalur[prioritas]["Durasi"]

        teks = (
            f"PRIORITAS: {prioritas} "
            f"({durasi} detik)"
        )

    else:
        teks = "TIDAK ADA KENDARAAN"

    cv2.putText(
        frame,
        teks,
        (20, y + 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )

    return frame
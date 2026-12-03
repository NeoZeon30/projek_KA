import cv2
import numpy as np

from data_kendaraan import AREA_JALUR, BOBOT


def deteksi_kendaraan(frame, model):

    hasil = {}

    for nama in AREA_JALUR:
        hasil[nama] = {
            "Motor": 0,
            "Mobil": 0,
            "Bus": 0,
            "Truk": 0,
            "Total_Bobot": 0
        }

    # Deteksi kendaraan menggunakan YOLO
    prediksi = model.predict(
        frame,
        conf=0.35,
        imgsz=640,
        verbose=False
    )

    # Menggambar area setiap jalur
    for nama, titik in AREA_JALUR.items():

        polygon = np.array(titik, dtype=np.int32)

        cv2.polylines(
            frame,
            [polygon],
            True,
            (255, 255, 0),
            2
        )

        cv2.putText(
            frame,
            nama,
            tuple(titik[0]),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 0),
            2
        )

    konversi = {
        "motorcycle": "Motor",
        "car": "Mobil",
        "bus": "Bus",
        "truck": "Truk"
    }

    for deteksi in prediksi:

        for box in deteksi.boxes:

            kelas = int(box.cls[0])
            nama_objek = model.names[kelas]

            if nama_objek not in konversi:
                continue

            jenis = konversi[nama_objek]

            x1, y1, x2, y2 = map(
                int, box.xyxy[0].tolist()
            )

            tengah = (
                (x1 + x2) // 2,
                (y1 + y2) // 2
            )

            # Menentukan area kendaraan
            for nama, titik in AREA_JALUR.items():

                polygon = np.array(
                    titik, dtype=np.int32
                )

                masuk = cv2.pointPolygonTest(
                    polygon,
                    tengah,
                    False
                )

                if masuk >= 0:
                    hasil[nama][jenis] += 1
                    break

            # Menampilkan kotak deteksi
            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                jenis,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

    # Menghitung bobot kendaraan setiap jalur
    for nama, data in hasil.items():

        data["Total_Bobot"] = sum(
            data[jenis] * BOBOT[jenis]
            for jenis in BOBOT
        )

    return hasil, frame
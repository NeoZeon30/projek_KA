import cv2

from ultralytics import YOLO

from kamera import deteksi_kendaraan
from inferensi import mekanisme_inferensi
from output import tampilkan_hasil


def main():

    print("Memuat model YOLO...")

    model = YOLO("yolo11n.pt")

    print("Membuka kamera...")

    kamera = cv2.VideoCapture(0)

    kamera.set(
        cv2.CAP_PROP_FRAME_WIDTH, 1280
    )

    kamera.set(
        cv2.CAP_PROP_FRAME_HEIGHT, 720
    )

    if not kamera.isOpened():

        print("Kamera tidak dapat dibuka!")
        return

    print("Kamera berhasil terhubung!")
    print("Tekan Q untuk keluar.")

    while True:

        berhasil, frame = kamera.read()

        if not berhasil:
            print("Gagal membaca kamera!")
            break

        frame = cv2.resize(
            frame, (1280, 720)
        )

        jalur, frame = deteksi_kendaraan(
            frame, model
        )

        jalur = mekanisme_inferensi(jalur)

        frame = tampilkan_hasil(
            frame, jalur
        )

        cv2.imshow(
            "AI Traffic Light - Kelompok 5",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    kamera.release()
    cv2.destroyAllWindows()

    print("Program berhasil dihentikan.")


if __name__ == "__main__":
    main()
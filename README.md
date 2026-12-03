# Lampu Lalu Lintas Adaptif - Kelompok 5 (PAM)

Jalankan: pip install -r flask opencv-python
Lalu jalankan programpython app.py -> buka (web local dari dijalankan.)

| File                                                          | Peran                                                   | Algoritma KA                    |
| ------------------------------------------------------------- | ------------------------------------------------------- | ------------------------------- |
| core/frame.py                                                 | Frame State_Jalur (slot & filler)                       | Representasi pengetahuan: Frame |
| core/rules.py                                                 | Rule 1-8 (IF-THEN)                                      | Production Rules                |
| core/inference.py                                             | Mesin inferensi                                         | Forward Chaining                |
| core/sumber.py                                                | Input: simulasi acak (Poisson + burst) / video (OpenCV) | Computer vision (MOG2)          |
| core/controller.py                                            | Pilih jalur, durasi, siklus hijau-kuning-merah          | Heuristik prioritas + aging     |
| app.py + templates/index.html & panel.html + static/style.css | Web real-time                                           | Output                          |

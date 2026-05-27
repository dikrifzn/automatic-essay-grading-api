import matplotlib.pyplot as plt
import numpy as np

# Data nilai
nilai_dosen = [80, 70, 95, 75, 78, 88, 90, 85]
nilai_sistem = [87.31, 85.47, 93.17, 86.97, 87.38, 91.43, 92.55, 91.22]

# Membuat scatter plot
plt.figure(figsize=(6,6))

plt.scatter(nilai_dosen, nilai_sistem)

# Garis diagonal ideal
x = np.linspace(60, 100, 100)
plt.plot(x, x)

# Judul dan label
plt.title('Scatter Plot Korelasi Nilai Dosen dan Sistem')
plt.xlabel('Nilai Dosen')
plt.ylabel('Nilai Sistem')

# Grid
plt.grid(True)

# Menampilkan grafik
plt.show()
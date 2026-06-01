import matplotlib.pyplot as plt
import numpy as np

# Data nilai
nilai_dosen = [100, 70, 70, 70, 70, 100, 100, 100]
nilai_sistem = [91.11, 
                69.83, 
                65.22, 
                70.88, 
                61.17,
                94.0,
                94.79, 
                93.85]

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
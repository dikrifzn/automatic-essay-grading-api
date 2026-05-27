import matplotlib.pyplot as plt

# Data penilaian
mahasiswa = [1, 2, 3, 4, 5, 6, 7, 8]
nilai_dosen = [80, 70, 95, 75, 78, 88, 90, 85]
nilai_sistem = [87.31, 85.47, 93.17, 86.97, 87.38, 91.43, 92.55, 91.22]

# Membuat grafik
plt.figure(figsize=(10, 5))

plt.plot(mahasiswa, nilai_dosen, marker='o', label='Nilai Dosen')
plt.plot(mahasiswa, nilai_sistem, marker='s', label='Nilai Sistem')

# Judul dan label
plt.title('Perbandingan Nilai Dosen dan Sistem')
plt.xlabel('Data Mahasiswa')
plt.ylabel('Nilai')

# Menampilkan legenda
plt.legend()

# Grid
plt.grid(True)

# Menampilkan grafik
plt.show()
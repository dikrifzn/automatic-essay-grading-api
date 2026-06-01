import matplotlib.pyplot as plt

# Data penilaian
mahasiswa = [1, 2, 3, 4, 5, 6, 7, 8]
nilai_dosen = [100, 70, 70, 70, 70, 100, 100, 100]
nilai_sistem = [91.11, 
                69.83, 
                65.22, 
                70.88, 
                61.17,
                94.0,
                94.79, 
                93.85]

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
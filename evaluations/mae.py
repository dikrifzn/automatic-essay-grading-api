from sklearn.metrics import mean_absolute_error

nilai_dosen = [
    100, 
    70, 
    70,
    70, 
    70, 
    100, 
    100, 
    100]
nilai_sistem = [91.11, 
                69.83, 
                65.22, 
                70.88, 
                61.17,
                94.0,
                94.79, 
                93.85]

# Hitung MAE
mae = mean_absolute_error(nilai_dosen, nilai_sistem)

# Hitung error per data
error_per_data = [round(abs(d - s), 2) for d, s in zip(nilai_dosen, nilai_sistem)]

for e in error_per_data:
    print(e)

print(f"MAE: {mae:.4f}")
from sklearn.metrics import root_mean_squared_error

nilai_dosen = [100, 70, 70, 70, 70, 100, 100, 100]
nilai_sistem = [87.31, 85.47, 93.17, 86.97, 87.38, 91.43, 92.55, 91.22]

rmse = root_mean_squared_error(nilai_dosen, nilai_sistem)

for d, s in zip(nilai_dosen, nilai_sistem):
    error = d - s
    error_abs = abs(error)
    error_sq = error ** 2

    print(round(error_abs, 2),",", round(error_sq, 2))

print(f"RMSE: {rmse:.4f}")
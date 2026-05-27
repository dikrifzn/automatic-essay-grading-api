from scipy.stats import pearsonr

nilai_dosen = [80, 70, 95, 75, 78, 88, 90, 85]
nilai_sistem = [87.31, 85.47, 93.17, 86.97, 87.38, 91.43, 92.55, 91.22]

pearson, _ = pearsonr(nilai_dosen, nilai_sistem)

print(f"Pearson Correlation: {pearson:.4f}")
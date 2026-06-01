from scipy.stats import pearsonr

nilai_dosen = [100, 70, 70, 70, 70, 100, 100, 100]
nilai_sistem = [91.11, 
                69.83, 
                65.22, 
                70.88, 
                61.17,
                94.0,
                94.79, 
                93.85]

pearson, _ = pearsonr(nilai_dosen, nilai_sistem)

print(f"Pearson Correlation: {pearson:.4f}")
# Customer Churn Research Framework

## Instalasi

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Gunakan Python 3.12. Di Mac, XGBoost membutuhkan `brew install libomp`.

Pakai versi paket persis dari `requirements.txt` supaya hasilnya identik.

## Isi

| File | Kapan dipakai |
|---|---|
| `Customer_Churn_Research_Framework_Optuna_FullMode.ipynb` | **Untuk menjalankan.** `FAST_MODE = False` (5-fold, 50 trial Optuna) dengan output `Final_Experiment_FullMode/`. Pilih Run All. Dengan `RESUME = True`, run yang sudah ada di `cv_progress.csv` tidak diulang. |
| `Customer_Churn_Research_Framework_Optuna_FastMode_executed.ipynb` | Arsip hasil FAST_MODE (3-fold, 20 trial), sumber angka PPT versi lama. Output-nya di `Final_Experiment_FastMode/` |
| `Customer_Churn_Research_Framework_Optuna_FullMode_executed.ipynb` | **Untuk melihat hasil** mode penuh (5-fold, 50 trial), sumber angka PPT sekarang |
| `Customer_Churn_Research_Framework_Rev.ipynb` | Arsip versi awal, tidak dipakai untuk PPT. Di sini Optuna memakai ruang pencarian yang sama dengan grid, dan tidak ada resume. Kalau dijalankan, notebook ini mengulang dari nol (sekitar 2 jam) ke folder `Final_Experiment_Reorganised/`. |
| `dataset/` | Data input |
| `Final_Experiment_FastMode/` | Hasil FAST_MODE (arsip) |
| `Final_Experiment_FullMode/cv_progress.csv` | Skor dan parameter 120 run mode penuh. **Ini kunci resume, jangan dihapus.** |
| `Final_Experiment_FullMode/test_metrics_grid_vs_optuna.csv` | Metrik data uji 64 konfigurasi Grid dan Optuna (sumber angka PPT slide 26–31), dibuat oleh sel terakhir bagian 11 notebook |
| `Final_Experiment_FullMode/comparison_results.xlsx` | Ranking dan pemenang |

## Pengaturan di sel konfigurasi

- `RESUME = False`: mengulang dari nol. Notebook menjalankan run satu per satu di 1 core: FAST_MODE sekitar 12 jam, mode penuh jauh lebih lama.
- `FAST_MODE = True`: uji cepat 3-fold, 20 trial. Ganti juga `OUTPUT` ke folder lain agar tidak tercampur.

## Menjalankan paralel (opsional)

`tools/parallel_runs.py` menjalankan 120 run secara paralel dengan kode sel notebook yang sama (hasil identik), lalu notebook cukup di-Run All dengan `RESUME = True`:

```bash
taskset -c 16-27 chrt -i 0 python -I tools/parallel_runs.py Customer_Churn_Research_Framework_Optuna_FullMode.ipynb 12
```

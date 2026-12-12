import re
import shutil
import csv
from pathlib import Path

# ================== CONFIG ==================
INPUT_ROOT = Path(r"C:\TFG\dataSet\FINAL\ESCLEROSIS_(SEGUNDO)\SIN_PREPROCESO\27919209\MSLesSeg Dataset")
OUTPUT_ROOT = Path(r"C:\TFG\PC_NUEVO_PRUEBA\Dataset\Prueba_esclerosis_v2")

OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
# ============================================

def find_file(folder: Path, suffix_token: str) -> Path | None:
    pattern = re.compile(rf".*_{re.escape(suffix_token)}\.nii\.gz$", re.IGNORECASE)
    matches = [p for p in folder.iterdir() if p.is_file() and pattern.match(p.name)]
    if not matches: return None
    matches.sort(key=lambda x: len(x.name))
    return matches[0]

def patient_to_case_id(patient_name: str) -> str:
    m = re.match(r"^P(\d+)$", patient_name.strip(), flags=re.IGNORECASE)
    if not m: raise ValueError(f"Error en nombre: {patient_name}")
    return f"CEREBRO_{int(m.group(1)):05d}"

def process_split(split_name: str, split_folder: Path, case_list: list):
    patient_dirs = sorted([p for p in split_folder.iterdir() if p.is_dir()])
    for patient_dir in patient_dirs:
        try:
            case_id = patient_to_case_id(patient_dir.name)
            src_folder = patient_dir / "T1" if (patient_dir / "T1").exists() else patient_dir
            
            flair = find_file(src_folder, "FLAIR")
            t1 = find_file(src_folder, "T1")
            mask = find_file(src_folder, "MASK")

            if all([flair, t1, mask]):
                shutil.copy2(flair, OUTPUT_ROOT / f"{case_id}_0000.nii.gz")
                shutil.copy2(t1, OUTPUT_ROOT / f"{case_id}_0001.nii.gz")
                shutil.copy2(mask, OUTPUT_ROOT / f"{case_id}.nii.gz")
                case_list.append(case_id)
                print(f"[OK] {case_id}")
        except Exception as e:
            print(f"[ERROR] {patient_dir.name}: {e}")

def main():
    processed_cases = []
    if (INPUT_ROOT / "train").exists(): process_split("train", INPUT_ROOT / "train", processed_cases)
    if (INPUT_ROOT / "test").exists(): process_split("test", INPUT_ROOT / "test", processed_cases)

    # Generar participants.tsv
    with open(OUTPUT_ROOT / "participants.tsv", 'w', newline='') as f:
        writer = csv.writer(f, delimiter='\t')
        writer.writerow(["participant_id", "mri_diagnosis"])
        # Ordenamos los IDs para que el TSV sea legible
        for idx, cid in enumerate(sorted(processed_cases)):
            diag = "suspicion" if idx < 53 else ""
            writer.writerow([cid, diag])

    print(f"\nFinalizado. {len(processed_cases)} casos procesados y TSV generado.")

if __name__ == "__main__":
    main()

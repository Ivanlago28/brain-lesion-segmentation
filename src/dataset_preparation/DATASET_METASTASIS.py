import os
import nibabel as nib
import numpy as np
import csv

# ================== CONFIG ==================
INPUT_ROOT = r"C:\TFG\dataSet\FINAL\TUMOR_(TERCERO)\SIN_PREPROCESO\original"
OUTPUT_ROOT = r"C:\TFG\PC_NUEVO_PRUEBA\Dataset\Prueba_metastasis_v2"

os.makedirs(OUTPUT_ROOT, exist_ok=True)
# ============================================

def select_study(files):
    candidates = [f for f in files if f.lower().endswith("_img.nii")]
    if not candidates: return None
    candidates.sort(key=lambda f: ("HR" in f.upper(), "GD" in f.upper()), reverse=True)
    return candidates[0]

def main():
    case_count = 1
    processed_cases = []

    for patient in sorted(os.listdir(INPUT_ROOT)):
        patient_path = os.path.join(INPUT_ROOT, patient)
        if not os.path.isdir(patient_path): continue

        files = os.listdir(patient_path)
        img_file = select_study(files)
        if not img_file: continue
        
        msk_file = img_file.replace("_img.nii", "_msk.nii")
        if msk_file not in files: continue

        case_str = f"CEREBRO_{case_count:05d}"
        
        # Imagen (Modalidad 0001 según tu pipeline)
        img_nii = nib.load(os.path.join(patient_path, img_file))
        nib.save(img_nii, os.path.join(OUTPUT_ROOT, f"{case_str}_0001.nii.gz"))

        # Binarización de Máscara
        msk_nii = nib.load(os.path.join(patient_path, msk_file))
        data = (msk_nii.get_fdata() > 0).astype(np.uint8)
        nib.save(nib.Nifti1Image(data, msk_nii.affine, msk_nii.header), 
                 os.path.join(OUTPUT_ROOT, f"{case_str}.nii.gz"))

        print(f"[OK] {patient} -> {case_str}")
        processed_cases.append(case_str)
        case_count += 1

    # Generar participants.tsv
    with open(os.path.join(OUTPUT_ROOT, "participants.tsv"), 'w', newline='') as f:
        writer = csv.writer(f, delimiter='\t')
        writer.writerow(["participant_id", "mri_diagnosis"])
        for idx, cid in enumerate(processed_cases):
            diag = "suspicion" if idx < 65 else ""
            writer.writerow([cid, diag])

    print(f"\nFinalizado. {len(processed_cases)} casos procesados y TSV generado.")

if __name__ == "__main__":
    main()

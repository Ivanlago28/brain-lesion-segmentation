# Reproduction guide

Based on the original thesis user appendix. Commands are historical examples, not tested in this repository. The original code uses local Windows paths; adapt these in a local copy before execution. Inspect notebook outputs and deletion operations before running.

## Data preparation

Download MSLesSeg and MetaS-RD from the sources in the README. Run the corresponding dataset preparation script. The multiple sclerosis script expects FLAIR and T1; the metastasis script expects T1 and binarizes masks. The scripts use fixed participant split thresholds; verify these against the intended cohort.

Run `src/preprocessing/Preprocessing.ipynb` in Jupyter with the required imaging libraries (ANTsPy, ANTsPyNet, NiBabel, SimpleITK, NumPy, OpenCV, SciPy). Configure local paths and the registration template. Required template filenames: `NMRI225_Flair.nii`, `mni_icbm152_t1_tal_nlin_sym_09a.nii`, `T1.nii`. Template binaries and redistribution terms remain pending.

## Environments

Original nnU-Net v2 environment: Windows, CUDA 12.6, PyTorch 2.6.0. Clone the upstream nnU-Net repository and install with `pip install -e .`. Set `nnUNet_raw`, `nnUNet_preprocessed`, and `nnUNet_results` to local directories.

Original U-Mamba environment: WSL2 Ubuntu 20.04, Python 3.10, CUDA 11.8.

```bash
conda create -n entorno_umamba python=3.10 -y
conda activate entorno_umamba
pip install torch==2.0.1 torchvision==0.15.2 --index-url https://download.pytorch.org/whl/cu118
pip install ninja wheel
pip install causal-conv1d==1.2.0.post2 --no-build-isolation
pip install mamba-ssm==1.2.0 --no-build-isolation
git clone https://github.com/bowang-lab/U-Mamba
cd U-Mamba/umamba
pip install -e .
```

Exact upstream commits and local trainer modifications are not yet recovered.

## Training and evaluation

Dataset IDs: 450, 550, 650 (MS); 810, 820, 830 (metastases), corresponding to MRI225, MNI152 and SRI24 respectively. Organize each dataset with `imagesTr`, `labelsTr`, `imagesTs`, `labelsTs` and `dataset.json`.

Example nnU-Net commands for dataset 450:

```bash
nnUNetv2_plan_and_preprocess -d 450 -pl nnUNetPlannerResEncM --verify_dataset_integrity
nnUNetv2_train 450 2d 0 -p nnUNetResEncUNetMPlans --npz
nnUNetv2_find_best_configuration 450 -c 2d -p nnUNetResEncUNetMPlans
```

Train folds 0 through 4 before selecting the configuration. Repeat with the intended 3D configuration. U-Mamba example:

```bash
nnUNetv2_plan_and_preprocess -d 450 --verify_dataset_integrity
nnUNetv2_train 450 2d 0 -tr nnUNetTrainerUMambaBot
```

Use `nnUNetv2_predict` with the matching trainer, plans and all five folds, then `nnUNetv2_apply_postprocessing` with the generated postprocessing pickle and plans JSON. Evaluate using `nnUNetv2_evaluate_folder` with test labels, predictions, dataset JSON and plans JSON. Verify the U-Mamba validation probability export and configuration-selection steps before attempting postprocessing; the original appendix does not fully specify them.

Inspect predictions and reference masks using BioImage Suite Web Editor and its Objectmap overlay.

The full thesis PDF is pending manual upload. No experiments have been rerun.

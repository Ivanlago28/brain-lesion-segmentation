# User guide — reproducing the original experiments

This guide expands Appendix I of the original thesis. Commands reproduce the documented workflow; they have not been executed or validated in this repository. Adjust local paths before running. The original source files are retained.

## A.1 System requirements

Windows with WSL2 and an NVIDIA CUDA-compatible GPU. The original work used native Windows for nnU-Net v2 and Ubuntu 20.04 under WSL2 for U-Mamba. Consult the [nnU-Net hardware and installation documentation](https://github.com/MIC-DKFZ/nnUNet).

## A.2 Virtual environments

### nnU-Net v2 (native Windows)

The thesis specifies NVIDIA driver 560.94 or newer for its CUDA 12.6 setup. Create and activate an isolated Python environment. For example, the following PowerShell environment creation commands are illustrative additions, not a verbatim record of the original installation:

```powershell
python -m venv entorno_nnUNet
.\entorno_nnUNet\Scripts\Activate.ps1
git clone https://github.com/MIC-DKFZ/nnUNet.git
cd nnUNet
pip install -e .
```

Editable installation permits local changes such as adjusting training epochs. The exact upstream revision and original trainer modifications have not been recovered.

Configure the three mandatory environment variables. Example PowerShell session settings (adapt paths):

```powershell
$env:nnUNet_raw = 'C:\TFG\nnUNet_raw'
$env:nnUNet_preprocessed = 'C:\TFG\nnUNet_preprocessed'
$env:nnUNet_results = 'C:\TFG\nnUNet_results'
```

These store raw NIfTI data, framework-preprocessed data, and training outputs respectively. Persist them in Windows environment settings if desired.

### U-Mamba (WSL2, Ubuntu 20.04)

Install the distribution from PowerShell:

```powershell
wsl --install -d Ubuntu-20.04
```

Inside Ubuntu, install Miniconda and initialize Conda when prompted. Reopen the shell if necessary.

```bash
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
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

U-Mamba requires Linux-compatible compilation of its causal convolution and selective scan kernels. The CUDA compiler/toolkit must be compatible with the installed PyTorch build; the appendix does not provide a complete toolkit installation recipe. Configure the environment variables for the WSL paths, for example:

```bash
export nnUNet_raw=/mnt/c/TFG/U-Mamba/data/nnUNet_raw
export nnUNet_preprocessed=/mnt/c/TFG/U-Mamba/data/nnUNet_preprocessed
export nnUNet_results=/mnt/c/TFG/U-Mamba/data/nnUNet_results
```

### MRI preprocessing environment

The original notebook was run in a separate environment named entorno_preprocesar using Jupyter. Its imaging dependencies include ANTsPy, ANTsPyNet, NiBabel, SimpleITK, NumPy, OpenCV and SciPy. Consult the notebook imports for the complete dependency list. Exact package versions and the original environment creation commands are not recorded in Appendix I.

## A.3 Dataset acquisition and organization

Download [MSLesSeg](https://springernature.figshare.com/articles/dataset/MSLesSeg_baseline_and_benchmarking_of_a_new_Multiple_Sclerosis_Lesion_Segmentation_dataset/27919209) and [MetaS-RD](https://molab.es/datasets-brain-metastasis-1/?type=metasrd) from their original providers. Respect their access and redistribution conditions.

Edit INPUT_ROOT and OUTPUT_ROOT in local copies of the scripts to match your data. Run the corresponding script:

```bash
python src/dataset_preparation/DATASET_ESCLEROSIS.py
python src/dataset_preparation/DATASET_METASTASIS.py
```

The scripts rename images and masks and generate participants.tsv. They use fixed participant thresholds; verify that the generated split matches the intended cohort before training.

## A.4 MRI preprocessing

Open src/preprocessing/Preprocessing.ipynb in Jupyter. Configure input_dir, base_dir, template, participants_file, id_col, col, col_value, case and idx.

Select one of the original registration templates (local paths shown):

```python
template = r'C:\TFG\PC_NUEVO_PRUEBA\Dataset\Templates\MRI225\NMRI225_Flair.nii'
# template = r'C:\TFG\PC_NUEVO_PRUEBA\Dataset\Templates\MNI152\mni_icbm152_t1_tal_nlin_sym_09a.nii'
# template = r'C:\TFG\PC_NUEVO_PRUEBA\Dataset\Templates\SRI24\T1.nii'

```

The paths above use a consistent local Templates directory; adjust to the actual files. Template binaries are pending manual import and license review.

Choose the dataset-specific call:

```python
# Multiple sclerosis: FLAIR + T1
preprocess_dataset(input_dir, base_dir, template, participants_file, id_col, col, col_value, case, idx=idx, sequence="flair+t1")

# Brain metastases: T1
# preprocess_dataset(input_dir, base_dir, template, participants_file, id_col, col, col_value, case, idx=idx, sequence="t1")

```

The original output path was C:\TFG\PC_NUEVO_PRUEBA\Resultados_preprocesamiento\nnUNet\input. Review the notebook's deletion operations before execution and keep backups.

## A.5 Experimental design

Transfer the resulting dataset to nnUNet_raw. Each dataset contains imagesTr, labelsTr, imagesTs, labelsTs and dataset.json.

| Dataset ID | Lesion type | Template |
|---|---|---|
| 450 | Multiple sclerosis | MRI225 |
| 550 | Multiple sclerosis | MNI152 |
| 650 | Multiple sclerosis | SRI24 |
| 810 | Brain metastases | MRI225 |
| 820 | Brain metastases | MNI152 |
| 830 | Brain metastases | SRI24 |

The following commands reproduce the appendix's 2D example for dataset 450. Repeat with the appropriate dataset ID and configuration for other experiments, including 3d_fullres. Exact local trainer changes and experiment-specific epoch settings remain undocumented.

## A.6 Training, inference and evaluation

### nnU-Net v2

Activate entorno_nnUNet. Plan and preprocess, then train all five folds:

```powershell
nnUNetv2_plan_and_preprocess -d 450 -pl nnUNetPlannerResEncM --verify_dataset_integrity
nnUNetv2_train 450 2d 0 -p nnUNetResEncUNetMPlans --npz
nnUNetv2_train 450 2d 1 -p nnUNetResEncUNetMPlans --npz
nnUNetv2_train 450 2d 2 -p nnUNetResEncUNetMPlans --npz
nnUNetv2_train 450 2d 3 -p nnUNetResEncUNetMPlans --npz
nnUNetv2_train 450 2d 4 -p nnUNetResEncUNetMPlans --npz
nnUNetv2_find_best_configuration 450 -c 2d -p nnUNetResEncUNetMPlans
```

Inference, postprocessing and evaluation (original paths, consolidated into single-line commands):

```powershell
nnUNetv2_predict -d Dataset450_Esclerosis_MRI225_BUENA -i C:\TFG\nnUNet_raw\Dataset450_Esclerosis_MRI225_BUENA\imagesTs -o C:\TFG\nnUNet_inference\450_predict -f 0 1 2 3 4 -tr nnUNetTrainer -c 2d -p nnUNetResEncUNetMPlans --save_probabilities

nnUNetv2_apply_postprocessing -i C:\TFG\nnUNet_inference\450_predict -o C:\TFG\nnUNet_inference\450_postprocessing -pp_pkl_file C:\TFG\nnUNet_results\Dataset450_Esclerosis_MRI225_BUENA\nnUNetTrainer__nnUNetResEncUNetMPlans__2d\crossval_results_folds_0_1_2_3_4\postprocessing.pkl -np 8 -plans_json C:\TFG\nnUNet_results\Dataset450_Esclerosis_MRI225_BUENA\nnUNetTrainer__nnUNetResEncUNetMPlans__2d\crossval_results_folds_0_1_2_3_4\plans.json

nnUNetv2_evaluate_folder C:\TFG\nnUNet_raw\Dataset450_Esclerosis_MRI225_BUENA\labelsTs C:\TFG\nnUNet_inference\450_postprocessing -djfile C:\TFG\nnUNet_raw\Dataset450_Esclerosis_MRI225_BUENA\dataset.json -pfile C:\TFG\nnUNet_results\Dataset450_Esclerosis_MRI225_BUENA\nnUNetTrainer__nnUNetResEncUNetMPlans__2d\crossval_results_folds_0_1_2_3_4\plans.json -o C:\TFG\nnUNet_inference\450_postprocessing\evaluacion_450_2d.json

```

### U-Mamba

Activate entorno_umamba in WSL2. Use the architecture-specific trainer:

```bash
conda activate entorno_umamba
nnUNetv2_plan_and_preprocess -d 450 --verify_dataset_integrity
nnUNetv2_train 450 2d 0 -tr nnUNetTrainerUMambaBot
nnUNetv2_train 450 2d 1 -tr nnUNetTrainerUMambaBot
nnUNetv2_train 450 2d 2 -tr nnUNetTrainerUMambaBot
nnUNetv2_train 450 2d 3 -tr nnUNetTrainerUMambaBot
nnUNetv2_train 450 2d 4 -tr nnUNetTrainerUMambaBot
```

The appendix does not specify validation probability export or configuration selection for U-Mamba. Verify how the postprocessing pickle is generated with the installed revision before proceeding. The original commands are retained below rather than silently filling this gap.

```bash
nnUNetv2_predict -d Dataset450_Esclerosis_MRI225_BUENA -i /mnt/c/TFG/U-Mamba/data/nnUNet_raw/Dataset450_Esclerosis_MRI225_BUENA/imagesTs -o /mnt/c/TFG/U-Mamba/data/nnUNet_inference/450_predict -f 0 1 2 3 4 -tr nnUNetTrainerUMambaBot -c 2d -p nnUNetPlans --save_probabilities

nnUNetv2_apply_postprocessing -i /mnt/c/TFG/U-Mamba/data/nnUNet_inference/450_predict -o /mnt/c/TFG/U-Mamba/data/nnUNet_inference/450_postprocessing -pp_pkl_file /mnt/c/TFG/U-Mamba/data/nnUNet_results/Dataset450_Esclerosis_MRI225_BUENA/nnUNetTrainerUMambaBot__nnUNetPlans__2d/crossval_results_folds_0_1_2_3_4/postprocessing.pkl -np 8 -plans_json /mnt/c/TFG/U-Mamba/data/nnUNet_results/Dataset450_Esclerosis_MRI225_BUENA/nnUNetTrainerUMambaBot__nnUNetPlans__2d/crossval_results_folds_0_1_2_3_4/plans.json

nnUNetv2_evaluate_folder /mnt/c/TFG/U-Mamba/data/nnUNet_raw/Dataset450_Esclerosis_MRI225_BUENA/labelsTs /mnt/c/TFG/U-Mamba/data/nnUNet_inference/450_postprocessing -djfile /mnt/c/TFG/U-Mamba/data/nnUNet_raw/Dataset450_Esclerosis_MRI225_BUENA/dataset.json -pfile /mnt/c/TFG/U-Mamba/data/nnUNet_results/Dataset450_Esclerosis_MRI225_BUENA/nnUNetTrainerUMambaBot__nnUNetPlans__2d/crossval_results_folds_0_1_2_3_4/plans.json -o /mnt/c/TFG/U-Mamba/data/nnUNet_inference/450_postprocessing/evaluacion_450_2d.json

```

The evaluation JSON files enable quantitative comparison. Verify the actual metrics exported by the installed version; Hausdorff distance is not assumed to be available from the standard evaluation command.

## A.7 Qualitative analysis

Use [BioImage Suite Web Editor](https://bioimagesuiteweb.github.io/webapp/editor.html) to load the MRI volume and overlay the predicted segmentation as an Objectmap. Compare with the ground-truth mask.

## Reproducibility limitations

The original thesis PDF and template binaries are pending manual import. Exact upstream revisions, trainer modifications and preprocessing dependency versions remain to be recovered. No experiments have been rerun. The examples above preserve the documented training workflow, not a guarantee of compatibility with current upstream releases.

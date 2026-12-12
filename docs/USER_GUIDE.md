# Appendix I: User guide

This appendix describes the steps necessary to reproduce the experiments carried out in this work on a new computer, starting from an unconfigured system.

This English adaptation follows Appendix I of the [original Spanish thesis](TFG_Iv%C3%A1n_Lago_Guerreira.pdf). Repository-specific notes are identified separately. Commands have not been rerun.

## A.1 System requirements

To reproduce the environment used in this work, a Windows system with WSL2 enabled and an NVIDIA CUDA-compatible GPU is recommended (although it may be possible to run both algorithms on a single Ubuntu 20.04 system). The original work used native Windows for nnU-Net v2 and Ubuntu 20.04 under WSL2 for U-Mamba. Consult the [nnU-Net hardware and installation documentation](https://github.com/MIC-DKFZ/nnUNet).

## A.2 Creation of virtual environments

Separate virtual environments were used in this thesis to satisfy the different dependencies of the code and algorithms. Correct configuration of the execution environments is essential for reproducibility. While nnU-Net v2 can run natively on Windows, U-Mamba requires a Linux-based environment to compile its specific kernels.

### 1. nnU-Net v2 (native Windows)

#### A. Drivers and compatibility

Section 1.4 of the thesis documents Windows 11, PyTorch 2.6.0 and CUDA 12.6 for nnU-Net v2. The thesis specifies NVIDIA driver 560.94 or newer for its CUDA 12.6 setup. 
#### B. Framework installation

Create and activate an isolated Python environment. For example, the following PowerShell environment creation commands are illustrative additions, not a verbatim record of the original installation:

```powershell
python -m venv entorno_nnUNet
.\entorno_nnUNet\Scripts\Activate.ps1
git clone https://github.com/MIC-DKFZ/nnUNet.git
cd nnUNet
pip install -e .
```

Editable installation permits local changes such as adjusting training epochs. The exact upstream revision and original trainer modifications have not been recovered.

#### C. Environment variables

Configure the three mandatory environment variables. Example PowerShell session settings (adapt paths):

```powershell
$env:nnUNet_raw = 'C:\TFG\nnUNet_raw'
$env:nnUNet_preprocessed = 'C:\TFG\nnUNet_preprocessed'
$env:nnUNet_results = 'C:\TFG\nnUNet_results'
```

These store raw NIfTI data, framework-preprocessed data, and training outputs respectively. Persist them in Windows environment settings if desired.

### 2. U-Mamba (WSL2, Ubuntu 20.04)

U-Mamba depends on causal convolution and selective scan layers requiring low-level C++ and CUDA compilation.

#### A. Distribution preparation

Install the distribution from PowerShell:

```powershell
wsl --install -d Ubuntu-20.04
```

#### B. Conda environment management

Inside Ubuntu, install Miniconda and initialize Conda when prompted. Reopen the shell if necessary.

```bash
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
conda create -n entorno_umamba python=3.10 -y
conda activate entorno_umamba
```

#### C. Critical dependencies

```bash
pip install torch==2.0.1 torchvision==0.15.2 --index-url https://download.pytorch.org/whl/cu118
pip install ninja wheel
pip install causal-conv1d==1.2.0.post2 --no-build-isolation
pip install mamba-ssm==1.2.0 --no-build-isolation
```

#### D. Architecture installation

```bash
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

The original notebook was run in a separate environment named entorno_preprocesar using Jupyter. Repository note: the notebook imports ANTsPy, ANTsPyNet, NiBabel, SimpleITK, NumPy, OpenCV, SciPy, Pandas, Matplotlib, Nilearn, Intensity Normalization, Batchgenerators and nnU-Net v2. Consult the notebook imports for the complete dependency list. Exact package versions and the original environment creation commands are not recorded in Appendix I.

## A.3 Dataset acquisition and organization

Download [MSLesSeg](https://springernature.figshare.com/articles/dataset/MSLesSeg_baseline_and_benchmarking_of_a_new_Multiple_Sclerosis_Lesion_Segmentation_dataset/27919209) and [MetaS-RD](https://molab.es/datasets-brain-metastasis-1/?type=metasrd) from their original providers. Respect their access and redistribution conditions.

Edit INPUT_ROOT and OUTPUT_ROOT in local copies of the scripts to match your data. Run the corresponding script:

```bash
python src/dataset_preparation/DATASET_ESCLEROSIS.py
python src/dataset_preparation/DATASET_METASTASIS.py
```

The scripts rename images and masks and generate participants.tsv.

According to Sections 3.1.2–3.1.3, both datasets used one acquisition per patient, with 60 training cases and 15 test cases. MSLesSeg used the first acquisition (time point T1), with FLAIR and T1 images and the associated mask. The original preparation script points to `MSLesSeg Dataset.zip` extracted contents. For MetaS-RD, the thesis specifies priority for HR, then GD/Gd, then the most recent acquisition; nonzero tumor labels are merged into one lesion class. The archived metastasis script prioritizes HR and GD but does not explicitly sort by acquisition date, so verify that fallback manually.

The notebook sets Python and NumPy seeds to 123 and samples the test partition by participant group using `random_state=1`. It saves train/test CSVs and can reuse them. These original CSVs are no longer available; preserve regenerated partitions across templates and architectures and verify the 60/15 counts. They use fixed participant thresholds; verify that the generated split matches the intended cohort before training.

## A.4 MRI preprocessing

Open src/preprocessing/Preprocessing.ipynb in Jupyter. Configure input_dir, base_dir, template, participants_file, id_col, col, col_value, case and idx.

Select one of the original registration templates (local paths shown):

```python
template = r'C:\TFG\PC_NUEVO_PRUEBA\data\templates\MRI225\NMRI225_Flair.nii'
# template = r'C:\TFG\PC_NUEVO_PRUEBA\data\templates\MNI152\mni_icbm152_t1_tal_nlin_sym_09a.nii'
# template = r'C:\TFG\PC_NUEVO_PRUEBA\data\templates\SRI24\T1.nii'

```

The paths above use a consistent local Templates directory; adjust to the actual files. The three template binaries are now included under `data/templates/`. Repository note: install Git LFS and run `git lfs pull` after cloning to retrieve MRI225. Redistribution terms remain subject to review.

Repository note: the final saved notebook cell has a multiple-sclerosis input path but an active metastasis (T1-only) call. Select the matching input path and sequence before execution. It also deletes existing output and split files; review these operations and retain generated split CSVs. The archived notebook is intentionally unchanged.

Choose the dataset-specific call:

```python
# Multiple sclerosis: FLAIR + T1
preprocess_dataset(input_dir, base_dir, template, participants_file, id_col, col, col_value, case, idx=idx, sequence="flair+t1")

# Brain metastases: T1
# preprocess_dataset(input_dir, base_dir, template, participants_file, id_col, col, col_value, case, idx=idx, sequence="t1")

```

The original output path was C:\TFG\PC_NUEVO_PRUEBA\Resultados_preprocesamiento\nnUNet\input. Review the notebook's deletion operations before execution and keep backups.

## A.5 Experimental design and training

Transfer the resulting dataset to nnUNet_raw. Each dataset contains imagesTr, labelsTr, imagesTs, labelsTs and dataset.json.

| Dataset ID | Lesion type | Template |
|---|---|---|
| 450 | Multiple sclerosis | MRI225 |
| 550 | Multiple sclerosis | MNI152 |
| 650 | Multiple sclerosis | SRI24 |
| 810 | Brain metastases | MRI225 |
| 820 | Brain metastases | MNI152 |
| 830 | Brain metastases | SRI24 |

Table 4.1 of the thesis records 15 completed experimental configurations: all 12 multiple-sclerosis combinations (three templates, two dimensions, two architectures), plus MRI225 metastasis with nnU-Net 2D and 3D and U-Mamba 3D. The remaining nine planned combinations were not executed due to computational limitations. Section 3.4.3 specifies the default `nnUNetTrainer` with ResEnc M plans for nnU-Net and `nnUNetTrainerUMambaBot` for U-Mamba. Five folds are trained and combined at inference; 2D and 3D are evaluated separately, not ensembled together.

The following commands reproduce the appendix's 2D example for dataset 450. Repeat with the appropriate dataset ID and configuration for other experiments, including 3d_fullres. Exact local trainer changes and experiment-specific epoch settings remain undocumented.

## A.6 Experimental design and execution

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

## A.7 Visualization and analysis of results

Use [BioImage Suite Web Editor](https://bioimagesuiteweb.github.io/webapp/editor.html) to load the MRI volume and overlay the predicted segmentation as an Objectmap. Compare with the ground-truth mask.

## Reproducibility limitations

The original thesis PDF and template binaries are included. The original environments, generated splits, checkpoints and evaluation JSON files are no longer available. Exact upstream revisions, trainer modifications, epoch counts and preprocessing dependency versions are not established. The saved notebook contains a final error output and is not a verified end-to-end execution. The original thesis is the reference for historical results. No experiments have been rerun. The examples above preserve the documented training workflow, not a guarantee of compatibility with current upstream releases.

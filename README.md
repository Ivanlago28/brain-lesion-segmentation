# Deep Learning-Based Brain Lesion Segmentation

Research project developed as a Bachelor's thesis at the University of Málaga, comparing nnU-Net v2 and U-Mamba for MRI brain lesion segmentation across spatial registration templates.

## Publication

[Deep Learning-Based Brain Lesion Segmentation Across MRI Registration Templates](https://doi.org/10.1007/978-3-032-43170-7_2).

## Research scope

The experiments compare 2D and 3D configurations on multiple sclerosis lesions and brain metastases using MRI225, MNI152 and SRI24 registration templates. The thesis reports that 3D configurations outperform 2D configurations in both datasets, while the relative benefit of U-Mamba depends on lesion morphology. These are findings of the original experiments, not independently reproduced results.

## Original sources

- [MSLesSeg dataset](https://springernature.figshare.com/articles/dataset/MSLesSeg_baseline_and_benchmarking_of_a_new_Multiple_Sclerosis_Lesion_Segmentation_dataset/27919209)
- [MetaS-RD dataset](https://molab.es/datasets-brain-metastasis-1/?type=metasrd) and [associated paper](https://doi.org/10.1038/s41597-023-02123-0)
- [nnU-Net](https://github.com/MIC-DKFZ/nnUNet) and [paper](https://doi.org/10.1038/s41592-020-01008-z)
- [U-Mamba](https://github.com/bowang-lab/U-Mamba) and [paper](https://arxiv.org/abs/2401.04722)
- [BioImage Suite Web](https://bioimagesuiteweb.github.io/webapp/editor.html)

## Experimental workflow

1. Obtain the datasets from their original providers and comply with their terms.
2. Organize cases and labels using the original dataset preparation scripts.
3. Perform MRI preprocessing, including bias-field correction, skull stripping and spatial registration.
4. Configure separate nnU-Net v2 and U-Mamba environments.
5. Plan and preprocess datasets, train five cross-validation folds, predict on the test set, postprocess and evaluate.
6. Inspect predicted masks with BioImage Suite Web.

## Repository contents

- `src/dataset_preparation/`: original dataset preparation scripts.
- `src/preprocessing/`: original preprocessing notebook.
- [User guide](docs/USER_GUIDE.md): environment setup and experimental workflow.

The thesis PDF and template binaries are pending manual import. Exact upstream revisions and local trainer modifications remain to be documented. No patient datasets or model weights are redistributed. No redistribution license has yet been assigned. Source text is imported without intentional code changes; line endings may differ from the original uploads.

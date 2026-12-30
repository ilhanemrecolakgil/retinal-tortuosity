<p align="center"><img src="figures/banner.png" alt="Retinal vessel tortuosity, measured with few or no annotated images" width="100%"></p>

<p align="center">
<img src="https://img.shields.io/badge/python-3.10+-0B5E7E" alt="Python 3.10+">
<img src="https://img.shields.io/badge/PyTorch-U--Net-0B5E7E" alt="PyTorch">
<img src="https://img.shields.io/badge/runs%20on-Google%20Colab-F2B35E" alt="Runs on Google Colab">
<img src="https://img.shields.io/badge/paper-under%20preparation-lightgrey" alt="Paper: under preparation">
</p>

<p align="center">
<a href="#the-idea">Idea</a> ·
<a href="#what-we-found">Findings</a> ·
<a href="#how-it-works">Method</a> ·
<a href="#quick-start">Quick start</a> ·
<a href="#which-approach-should-i-use">Guidelines</a> ·
<a href="#citation">Citation</a>
</p>

Code for the paper **Improving retinal vessel tortuosity measurement with few or no annotated images: a tracer-guided pipeline, comparison with existing models, and practical guidelines** by İlhan Emre Çolakgil, Faculty of Medicine, Tekirdağ Namık Kemal University.

---

## The idea

How much the vessels of the retina bend, their **tortuosity**, has been associated with diabetic retinopathy, glaucoma and cardiovascular risk factors. Measuring it in a new collection of photographs usually means annotating many images by hand and training a network on them.

This project asks two questions:

1. **Does a good vessel mask give a good tortuosity value?** Not necessarily.
2. **Can we measure it with little or no annotation?** Yes, with an error that did not differ detectably from that of a network trained on 10–24 annotated images.

## What we found

> **Networks draw vessels straighter than people do.** Across four public datasets they underestimated tortuosity by 9–19% on average, and their segmentation scores did not show it.

> **A step without training helps.** Restoring dropped thin vessels reduced this underestimate in every network tested. Added to FSG-Net, a state-of-the-art network, it gave the lowest error of all methods tested.

<p align="center"><img src="figures/segmentation_vs_tortuosity.png" alt="Pixel F1 against tortuosity error for each method; arrows show the effect of recovery" width="620"></p>
<p align="center"><em>Lower is better. Arrows: the effect of adding recovery. The tortuosity error falls even where pixel F1 does not rise.</em></p>

Means over CHASE_DB1, STARE, DRIVE and HRF, 65 test images:

| Method | Annotated images | Pixel F1 | Tortuosity error | Bias | Correlation with manual |
|:--|:-:|:-:|:-:|:-:|:-:|
| Tracer only | 0 | 67.8% | 12.9% | −3.6% | 0.58 |
| VascX | 0 | 77.4% | 18.6% | −18.5% | 0.84 |
| **Ours**, zero-shot + recovery | **0** | 77.0% | 12.4% | −11.8% | 0.79 |
| **Ours**, adapted + recovery | **1** | 80.5% | 14.3% | −14.1% | 0.82 |
| **Ours**, adapted + recovery | **1–3** | 80.6% | 12.6% | −11.9% | 0.80 |
| FSG-Net | 10–24 | **82.8%** | 12.3% | −11.7% | 0.76 |
| FSG-Net + **our recovery** | 10–24 | 80.9% | **10.3%** | −9.3% | **0.87** |

<details>
<summary><b>How to read this table</b></summary>
<br>

- **Annotated images:** from the target dataset. 1–3 means one image per disease class.
- **Pixel F1:** inside the area where tortuosity is measured.
- **Tortuosity error:** median absolute difference from tortuosity measured on manual masks.
- **Bias:** negative means the method reads too low. The tracer's small average hides large errors of opposite sign on different datasets.
- **Correlation:** Spearman, per dataset, then averaged.
- In our own models recovery mainly corrected bias. In FSG-Net it also improved the ranking of eyes.

</details>

<details>
<summary><b>See the masks of every method</b></summary>
<br>
<p align="center"><img src="figures/examples.png" alt="Example segmentations of all methods on four datasets" width="100%"></p>
<p align="center"><em>White: agrees with the manual mask. Red: extra. Blue: missed.</em></p>
</details>

## How it works

```mermaid
flowchart LR
    A([Photograph]) --> B["<b>1. Propose</b><br/>rule-based tracer"]
    B --> C["<b>2. Refine</b><br/>small U-Net"]
    C --> D["<b>3. Recover</b><br/>dropped thin vessels"]
    B -. tracer mask .-> D
    D --> E["<b>4. Measure</b><br/>curvature"]
    E --> F([Tortuosity])
```

| Stage | What happens | Needs annotation? |
|:--|:--|:-:|
| **1. Propose** | Sato, Frangi and top-hat filters mark everything that looks like a vessel | No |
| **2. Refine** | A small U-Net, pre-trained on other datasets, removes false detections | No, or 1–3 images to adapt it |
| **3. Recover** | Faint vessels come back where the network gives them some support and they connect to accepted vessels | No |
| **4. Measure** | Centrelines are smoothed (σ = 4 px) and their mean absolute curvature is calculated | No |

<details>
<summary><b>Detailed pipeline figure</b></summary>
<br>
<p align="center"><img src="figures/pipeline.png" alt="Pipeline: measurement and training" width="100%"></p>
</details>

## Quick start

### Try it in a minute, without data

This test draws vessels of known curvature and measures them:

```bash
pip install -r requirements.txt
python scripts/synthetic_vessels.py
```

A straight vessel should read close to zero. With too little smoothing it does not, because the steps between pixels are counted as bends:

<p align="center"><img src="figures/synthetic.png" alt="Synthetic vessels measured at three smoothing settings" width="680"></p>

### Reproduce the paper

The notebooks are written for Google Colab and save everything to your Google Drive. Run them in this order:

| | Notebook | What it does | Runtime |
|:-:|:--|:--|:--|
| 1 | [`1_main_experiments.ipynb`](notebooks/1_main_experiments.ipynb) | Downloads the data, trains and adapts the networks, runs FSG-Net and VascX, segmentation results | GPU, several hours |
| 2 | [`2_tortuosity.ipynb`](notebooks/2_tortuosity.ipynb) | Main tortuosity results, sensitivity to smoothing, where the error comes from | CPU |
| 3 | [`3_checks_and_figures.ipynb`](notebooks/3_checks_and_figures.ipynb) | Independent measurement with [skan](https://github.com/jni/skan), bias analysis, example figure | CPU |

Notebooks 1 and 2 save their progress. If Colab disconnects, run them again and they continue.

> [!IMPORTANT]
> Take tortuosity values from **notebook 2**. Notebook 1 uses a lighter smoothing, which the paper reports only to show what insufficient smoothing does.

## Which approach should I use?

| Your situation | Suggestion |
|:--|:--|
| No annotated images | Zero-shot model with recovery |
| One to three images can be annotated | Adapt for better outlines. For tortuosity, cover each disease class and compare with the unadapted model |
| You already have a trained network | Add recovery when tortuosity is the goal |
| Exact outlines are the goal | A fully trained network without recovery |
| Comparing groups | One model, one threshold and one smoothing for everyone |
| Comparing two eyes | Do not interpret small differences |

**Before measuring your own images,** draw a straight vessel at their size and measure it. If it does not read close to zero, increase the smoothing first.

<details>
<summary><b>If you develop segmentation methods</b></summary>
<br>

1. Report the biomarker as well as the overlap score.
2. Validate the measurement on vessels of known curvature, and show results at more than one smoothing.
3. Report bias and per-eye error separately. A method can come closer to manual through a change in bias alone.
4. State how reliably pairs of eyes are put in the right order.
5. Report agreement with and without image-specific scaling, such as disc diameter.

</details>

## What is in this repository

```
retinal-tortuosity/
├── notebooks/          the three notebooks above
├── scripts/            test on synthetic vessels, figures
├── figures/            figures of the paper
├── requirements.txt
└── CITATION.cff
```

**Trained weights, predicted masks and per-image results:** Zenodo, *DOI to be added*.

**Datasets** are not included. Notebook 1 downloads DRIVE, STARE, CHASE_DB1, HRF and FIVES from public sources; please follow the licence of each. The figures show a few examples from them.

## Good to know

- This is research code, **not a medical device**.
- Recovery was developed on the same test images and needs to be confirmed on a new dataset.
- Values depend on camera and image size. Do not compare them between datasets.
- An independent measurement confirmed the effect of recovery for turning angle, but not for the ratio of arc to chord.

## Citation

If this work helps you, please cite it. GitHub shows the reference under **Cite this repository**, from [`CITATION.cff`](CITATION.cff). The journal reference will be added after publication.

## Acknowledgements

This work builds on [FSG-Net](https://github.com/ZombaSY/FSG-Net-pytorch), VascX and [skan](https://github.com/jni/skan), and on the public datasets DRIVE, STARE, CHASE_DB1, HRF, FIVES and REFUGE. Thanks to their authors for sharing them.

<p align="center"><sub>Questions or problems? Please open an issue.</sub></p>

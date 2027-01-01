# SMR: Learning Streaming Motion Retargeting from Human Motion Semantics

[**Project**](https://logosintelligencelab.github.io/SMR/) · [**arXiv**](https://arxiv.org/abs/2610.29169) · [**Inference Code**](https://github.com/LogosIntelligenceLab/Sim2real-Workbench/tree/main/src/motion/smr) · [**Hugging Face**](https://huggingface.co/SuLvXiangXin/SMR-G1-v1.0) · [**Technical Blog**](https://logosintelligence.ai/research/humaniom-wbc/#tele-smr) · [**BibTeX**](#bibtex)

[Chun Gu](https://sulvxiangxin.github.io/), [Juntong Zhang](https://juntongz.github.io/), [Jingyu Li](https://sii-whaleice.github.io/), [Li Zhang](https://lzrobots.github.io/)

**SMR** converts live human motion into whole-body motion references for the Unitree G1. We adapt human body landmarks to the robot’s proportions, train physics-based experts to track them in simulation, and use the resulting trajectories to train a causal Transformer. At 50 Hz, the Transformer predicts G1 joint angles and pelvis motion using only current and past human poses.

![SMR training pipeline from human motion and robot-aware landmark targets to simulated physics experts and a single streaming Transformer](docs/static/images/pipeline.jpg)

## News

- **December 2026** · We released the [C++ inference code](https://github.com/LogosIntelligenceLab/Sim2real-Workbench/tree/main/src/motion/smr) and the [SMR-G1-v1.0 ONNX checkpoint](https://huggingface.co/SuLvXiangXin/SMR-G1-v1.0).
- **December 2026** · The [Humaniom-WBC technical blog](https://logosintelligence.ai/research/humaniom-wbc/#tele-smr) shows how we use SMR for teleoperation and compares its motion references with those from GMR and NMR.

## Getting Started

To run SMR on the Unitree G1, follow the [SMR setup guide in Sim2real Workbench](https://github.com/LogosIntelligenceLab/Sim2real-Workbench/blob/main/src/motion/retarget/README.md#smr).

## BibTeX

```bibtex
@article{gu2026smr,
  title={SMR: Learning Streaming Motion Retargeting from Human Motion Semantics},
  author={Gu, Chun and Zhang, Juntong and Li, Jingyu and Zhang, Li},
  journal={arXiv preprint},
  year={2026},
}
```

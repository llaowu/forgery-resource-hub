# 伪造检测资源全景地图（点击节点内蓝色文字直达网页）

## 1. 相关团队主页、工具与成果
- [FakeTrace 开源工具包（自带 Web 界面）](https://github.com/qiangxu-sjtu/FakeTrace)
- [Qiang Xu 个人主页](https://qiangxu-sjtu.github.io/)
- [计算机学院教师官方页](https://cs.sjtu.edu.cn/jiaoshiml/xuqiang.html)
- 代表论文（代码开源状态已核实）
  - [CSUR 2025 综述（AI 生成内容取证全景，一作）](https://dl.acm.org/doi/10.1145/3760526)
  - [PrePurify（PR 2026 数据净化，暂未检索到公开代码）](https://doi.org/10.1016/j.patcog.2026.113271)
  - [数据归一化一致性数据筛选（Neurocomputing）](https://doi.org/10.1016/j.neucom.2025.131838)
  - [RED 最新预印本（arXiv 免费 HTML 全文）](https://arxiv.org/abs/2609.36822)
- [DBLP 论文全记录（认准 Qiang Xu 0007）](https://dblp.org/pid/43/1230-7)

## 2. 免训练横评：语音防伪模型竞技场（Arena）
- [Arena 在线排行榜与项目主页](https://bitmanagerai-speech-lab.github.io/aasist4_release/)
- [74 个开源模型权重总仓（HF）](https://huggingface.co/SpeechAntiSpoofingBenchmarks)
- [AASIST4 / Arena 开源评测代码](https://github.com/lab260ai/AASIST4)
- [speech-spoof-bench pip 包](https://pypi.org/project/speech-spoof-bench/)
- [数据集版本清单 arena-manifest](https://huggingface.co/datasets/SpeechAntiSpoofingBenchmarks/arena-manifest)
- 怎么用：下载某模型提交目录中的 scores.txt，不用显卡直接统计分组漏检率

## 3. 横评涉及的 10 个代表模型（附权重与代码）
- [AASIST（EER 13.60%）](https://huggingface.co/SpeechAntiSpoofingBenchmarks/AASIST)
- [AASIST-L（EER 12.63%）](https://huggingface.co/SpeechAntiSpoofingBenchmarks/AASIST-L)
- [RawNetLite（EER 61.18%）](https://huggingface.co/SpeechAntiSpoofingBenchmarks/RawNetLite)
- [Whisper-MFCC-MesoNet（EER 12.91%）](https://huggingface.co/SpeechAntiSpoofingBenchmarks/WhisperMFCCMesoNet)
- [W2V2-AASIST（EER 1.34%）](https://huggingface.co/SpeechAntiSpoofingBenchmarks/W2V2-AASIST)
- [Forensics-WavLM（EER 1.11%）](https://huggingface.co/SpeechAntiSpoofingBenchmarks/Forensics-WavLM-Base)
- [XLSR-SLS（EER 0.60%）](https://huggingface.co/SpeechAntiSpoofingBenchmarks/XLSR-SLS)
- [ProSDD-ASV19（EER 3.71%）](https://huggingface.co/SpeechAntiSpoofingBenchmarks/ProSDD-ASV19)
- [Fake-Mamba（EER 0.31%）](https://huggingface.co/SpeechAntiSpoofingBenchmarks/Fake-Mamba)
- [DF-Arena-1B（EER 1.89%）](https://huggingface.co/SpeechAntiSpoofingBenchmarks/DF_Arena_1B_V_1)

## 4. 情感语音数据集（区分免申请镜像与官方申请）
- EmoFake（悲伤向 4 类情绪转换，2 说话人测试子集）
  - [Arena 镜像（17,500 条带标签与 79 份打分）](https://huggingface.co/datasets/SpeechAntiSpoofingBenchmarks/EmoFake_test)
  - [DeepFense 镜像（免申请直下）](https://huggingface.co/datasets/DeepFense/EmoFake)
  - [原论文 arXiv（核实 S1–S7 定义与许可）](https://arxiv.org/abs/2211.05363)
- [EmoSpoof-TTS 镜像（另一情感伪造测试基准）](https://huggingface.co/datasets/SpeechAntiSpoofingBenchmarks/EmoSpoofTTS)
- [RAVDESS 情感语音库 HF 镜像（8 类情绪）](https://huggingface.co/datasets/birgermoell/ravdess)
- [CREMA-D 音视频情感库（官方登记申请）](https://github.com/CheyneyComputerScience/CREMA-D)
- [ESD 中英情感语音库（训练高情感 TTS 常用）](https://github.com/HLTSingapore/Emotional-Speech-Data)
- [ASVspoof 官方赛事与数据申请](https://www.asvspoof.org/)

## 5. 图像与视频伪造检测
- [DeepfakeBench（30+ 检测器统一框架，入门首选）](https://github.com/SCLBD/DeepfakeBench)
- [TruFor（检测+像素级篡改定位）](https://github.com/grip-unina/TruFor)
- [CAT-Net（压缩域取证定位）](https://github.com/mjkwon2021/CAT-Net)
- [FaceForensics++ 官方申请](https://github.com/ondyari/FaceForensics)
- [Celeb-DF 官方申请](https://github.com/yuezunli/celeb-deepfakeforensics)

## 6. 提取情感与韵律特征的工具
- [openSMILE（eGeMAPS 标准声学特征，CPU 可跑）](https://github.com/audeering/opensmile)
- [Parselmouth（Python 调 Praat 画基频 F0 曲线）](https://github.com/YannickJadoul/Parselmouth)

## 7. 全量声学韵律实测（17,500 条音频）
- [网页实测结果与图表](https://llaowu.github.io/forgery-resource-hub/#prosody)
- 用 Praat 逐条测量基频波动、音高跨度与谐噪比（纯 CPU）
- [逐条声学特征表 CSV](https://github.com/llaowu/forgery-resource-hub/blob/main/prosody_features.csv)
- [一键复现脚本 runprosody.py](https://github.com/llaowu/forgery-resource-hub/blob/main/runprosody.py)

#!/bin/sh
# v9: dtb-stock의 eMMC 노드(sdhci@7824900)에서 ICE / bus-scaling / PM-QoS 속성 제거.
# DTB를 바이너리 상태로 fdtput(libfdt)으로 직접 수정한다. (dts 왕복 변환은 문자열 속성을 깨뜨림)
# 사용: sh tools/patch_sdhci.sh file.dtb [file.dtb ...]   (device-tree-compiler 패키지 필요)
set -e
N=/soc.0/sdhci@7824900
for f in "$@"; do
	fdtput -d "$f" $N qcom,bus-bw-vectors-bps qcom,msm-bus,name qcom,msm-bus,num-cases \
		qcom,msm-bus,num-paths qcom,msm-bus,vectors-KBps sdhc-msm-crypto qcom,ice-clk-rates \
		qcom,cpu-affinity qcom,cpu-affinity-mask qcom,cpu-dma-latency-us \
		qcom,scaling-lower-bus-speed-mode
	fdtput -t x "$f" $N clocks 2d 691e0caa 2d 9ad6fb96
	fdtput -t s "$f" $N clock-names iface_clk core_clk
done

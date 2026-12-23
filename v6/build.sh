#!/bin/sh
# Run at the FP3 kernel root after applying patches 0001 and 0002:
#   sh /path/to/v6/build.sh
set -e
V6=$(dirname "$(readlink -f "$0")")
# v7: early ramoops log; drop the UART earlycon (UART2 clock may be off)
grep -q t713_ramcon arch/arm64/kernel/setup.c || git apply "$V6"/patches/0003-*.patch
sed -i '/earlycon=/d' "$V6"/dts/*.dts
# 0004 (v7): GCC reset controller (USB core/phy/por BCR) for msm_otg core_reset
grep -q gcc_8976_resets drivers/clk/msm/clock-gcc-8976.c || git apply "$V6"/patches/0004-*.patch
# 0004: return instead of dereferencing NULL in smem_get_ddr_manufacturer_id
F=drivers/soc/qcom/socinfo.c
grep -A1 'Failed to read SMEM_ID_VENDOR2' $F | grep -q 'return;' ||
	sed -i '/Failed to read SMEM_ID_VENDOR2/a\		return;' $F
grep -A1 'Failed to read SMEM_ID_VENDOR2' $F | grep -q 'return;' ||
	{ echo "0004 socinfo fix not applied"; exit 1; }
# camera off: audio avtimer.c must not call into the camera ISP driver
A=techpack/audio/dsp/avtimer.c
grep -q '^#define msm_isp_set_avtimer_fptr' $A ||
	sed -i '/^static void avcs_set_isp_fptr/i\#define msm_isp_set_avtimer_fptr(x) ((void)(x))' $A
grep -q '^#define msm_isp_set_avtimer_fptr' $A ||
	{ echo "avtimer fix not applied"; exit 1; }
# 0005 (v10): sdhci_msm_config_pinctrl_drv_type dereferenced NULL pctrl_data (no pinctrl in DT) -> Oops at 200MHz
grep -q 'T713: no pinctrl in DT' drivers/mmc/host/sdhci-msm.c || git apply "$V6"/patches/0005-*.patch
grep -q 'T713: no pinctrl in DT' drivers/mmc/host/sdhci-msm.c ||
	{ echo "0005 sdhci-msm fix not applied"; exit 1; }
# 0006 (v15): msm8976 DSI PLL (28nm HPM)
[ -f drivers/clk/msm/mdss/mdss-dsi-pll-28hpm.c ] || git apply "$V6"/patches/0006-*.patch
# 0007 (v25): qpnp-regulator used vreg->rdev before regulator_register() returned
grep -q 'T713: regulator_register' drivers/regulator/qpnp-regulator.c || git apply "$V6"/patches/0007-*.patch
# 0008 (v28): CPU hotplug BUG when msm-cpufreq has not probed
grep -q 'No CPU clocks yet' drivers/cpufreq/qcom-cpufreq.c || git apply "$V6"/patches/0008-*.patch
export ARCH=arm64 CROSS_COMPILE=${CROSS_COMPILE:-aarch64-linux-gnu-}
make O=out lineageos_FP3_defconfig
scripts/kconfig/merge_config.sh -m -O out out/.config "$V6/config/t713-stage1.config"
# camera off: msm_sensor_init_module panics with the stock DTB
scripts/config --file out/.config -d MSMB_CAMERA -d MSM_CAMERA
make O=out olddefconfig
for c in ARCH_MSM8976 PINCTRL_MSM8976 SERIAL_MSM_CONSOLE PSTORE_RAM; do
	grep -q "^CONFIG_$c=y" out/.config || { echo "CONFIG_$c missing"; exit 1; }
done
grep -E 'CAMERA|MSMB|SPECTRA' out/.config || true
make O=out -j"$(nproc)" CC="${CROSS_COMPILE}gcc" KCFLAGS="-w" Image.gz
if grep -q msm_sensor_init_module out/System.map; then
	echo "camera sensor code is still built in"; exit 1
fi
make O=out scripts
mkdir -p out/t713
for f in "$V6"/dts/*.dts; do
	n=$(basename "$f" .dts)
	cpp -nostdinc -undef -D__DTS__ -x assembler-with-cpp -I include -I "$V6/dts" "$f" |
		out/scripts/dtc/dtc -I dts -O dtb -p 1024 -o out/t713/$n.dtb -
done
ls -l out/arch/arm64/boot/Image.gz out/t713
# v7: DTBs from the working stock-based test image (soc.0 / eMMC / reserved-memory fixes + USB resets)
cp "$V6"/dtb-stock/*.dtb out/t713/
# v9: 다음 Oops를 정확히 해독할 수 있게 심볼 파일을 같이 저장
cp out/System.map out/t713/
gzip -c out/vmlinux > out/t713/vmlinux.gz
ls -l out/t713

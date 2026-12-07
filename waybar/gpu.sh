#!/usr/bin/env bash
# GPU usage + VRAM usage for waybar (custom/gpu, return-type json).
# Shows the NVIDIA dGPU; the AMD iGPU is listed in the tooltip.
# If the dGPU is runtime-suspended we do NOT call nvidia-smi, since that
# would wake it up (and drain battery) just to report 0%.

nv_dev="" amd_dev=""
for d in /sys/bus/pci/devices/*; do
    [[ $(cat "$d/class" 2>/dev/null) == 0x03* ]] || continue
    case $(cat "$d/vendor") in
        0x10de) nv_dev=$d ;;
        0x1002) amd_dev=$d ;;
    esac
done

text="" tooltip=""

if [[ -n $nv_dev ]]; then
    if [[ $(cat "$nv_dev/power/runtime_status") == suspended ]]; then
        text="/ G off "
        tooltip="NVIDIA: suspended"
    else
        IFS=', ' read -r util used total < <(nvidia-smi \
            --query-gpu=utilization.gpu,memory.used,memory.total \
            --format=csv,noheader,nounits 2>/dev/null)
        if [[ -n $total ]]; then
            vram=$(( used * 100 / total ))
            text="/ G ${util}% / V ${vram}% "
            tooltip="NVIDIA: ${util}%  VRAM ${used}/${total} MiB"
        fi
    fi
fi

if [[ -n $amd_dev && -r $amd_dev/gpu_busy_percent ]]; then
    a_util=$(cat "$amd_dev/gpu_busy_percent")
    a_used=$(( $(cat "$amd_dev/mem_info_vram_used") / 1048576 ))
    a_total=$(( $(cat "$amd_dev/mem_info_vram_total") / 1048576 ))
    tooltip+="${tooltip:+\n}AMD iGPU: ${a_util}%  VRAM ${a_used}/${a_total} MiB"
    # No NVIDIA card / no reading: fall back to the iGPU in the bar.
    [[ -z $text ]] && text="/ G ${a_util}% / V $(( a_used * 100 / a_total ))% "
fi

printf '{"text":"%s","tooltip":"%s"}\n' "$text" "$tooltip"

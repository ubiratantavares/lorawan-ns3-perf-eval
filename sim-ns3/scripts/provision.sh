#!/usr/bin/env bash
# Provisiona sim-ns3/ns-3.48 (ns-3.48 + lorawan 0.3.7) e instala a ponte de build
# do cenario lorawan-eval-scenario. Ver docs/adr/001 e docs/adr/004. Idempotente.
set -euo pipefail

SIM_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ROOT="$(cd "${SIM_DIR}/.." && pwd)"
NS3="${SIM_DIR}/ns-3.48"

if [[ ! -d "${NS3}" ]]; then
  tar -xjf "${ROOT}/zip/ns-3.48.tar.bz2" -C "${SIM_DIR}"
fi
if [[ ! -d "${NS3}/src/lorawan" ]]; then
  unzip -q "${ROOT}/zip/lorawan-0.3.7.zip" -d "${NS3}/src"
  mv "${NS3}/src/lorawan-0.3.7" "${NS3}/src/lorawan"
fi

# ADR-001: includes explicitos exigidos pelo ns-3.48
grep -q 'ns3/log.h' "${NS3}/src/lorawan/model/logical-lora-channel.cc" ||
  sed -i 's|#include "logical-lora-channel.h"|&\n\n#include "ns3/log.h"|' \
    "${NS3}/src/lorawan/model/logical-lora-channel.cc"
add_includes() { # $1=arquivo, demais=cabecalhos ns3/*.h
  local p="$1"; shift
  for h in "$@"; do
    grep -q "ns3/${h}.h" "${p}" || sed -i "0,/^#include \"ns3\//s||#include \"ns3/${h}.h\"\n&|" "${p}"
  done
}
T="${NS3}/src/lorawan/test"
add_includes "${T}/lorawan-test-suite.cc" class-a-end-device-lorawan-mac end-device-lora-phy \
  end-device-lorawan-mac logical-lora-channel-helper logical-lora-channel lora-channel \
  lorawan-mac-helper lorawan-mac propagation-delay-model propagation-loss-model \
  simple-end-device-lora-phy sub-band
add_includes "${T}/utilities.cc" lorawan-mac-helper propagation-delay-model propagation-loss-model
add_includes "${T}/network-server-test-suite.cc" end-device-lorawan-mac

# ADR-004: host com CMake < 3.25 (ex.: Ubuntu 22.04 = 3.22.1)
sed -i 's/cmake_minimum_required(VERSION 3.25..3.25)/cmake_minimum_required(VERSION 3.22..3.25)/' \
  "${NS3}/CMakeLists.txt"

# Ponte de build versionada
mkdir -p "${NS3}/scratch/lorawan-eval"
cp "${SIM_DIR}/cmake/scratch-lorawan-eval-CMakeLists.txt" "${NS3}/scratch/lorawan-eval/CMakeLists.txt"

echo "Provisionado. Proximo passo:"
echo "  cd ${NS3} && ./ns3 configure --build-profile=optimized --enable-modules=lorawan \\"
echo "    --enable-tests --enable-examples -- -DNS3_CCACHE=OFF -DNS3_WARNINGS=ON -DNS3_WARNINGS_AS_ERRORS=ON"
echo "  ./ns3 build lorawan-eval-scenario -j 4"

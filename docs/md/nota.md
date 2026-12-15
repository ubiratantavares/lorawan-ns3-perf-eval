# Nota Técnica — Caracterização de Hardware e Paralelismo Híbrido (`RNF-002`)

## 1. Coleta Empírica no Host Experimental

Comando executado:

```bash
lscpu
```

Saída no console do terminal:

```text
Arquitetura:                  x86_64
  Modo(s) operacional da CPU: 32-bit, 64-bit
  Address sizes:              39 bits physical, 48 bits virtual
  Ordem dos bytes:            Little Endian
CPU(s):                       12
  Lista de CPU(s) on-line:    0-11
ID de fornecedor:             GenuineIntel
  Nome do modelo:             13th Gen Intel(R) Core(TM) i7-1355U
    Família da CPU:           6
    Modelo:                   186
    Thread(s) per núcleo:     2
    Núcleo(s) por soquete:    10
    Soquete(s):               1
    Step:                     3
    CPU MHz máx.:             5000,0000
    CPU MHz mín.:             400,0000
    BogoMIPS:                 5222.40
    Opções:                   fpu vme de pse tsc msr pae mce cx8 apic sep mtrr p
                              ge mca cmov pat pse36 clflush dts acpi mmx fxsr ss
                              e sse2 ss ht tm pbe syscall nx pdpe1gb rdtscp lm c
                              onstant_tsc art arch_perfmon pebs bts rep_good nop
                              l xtopology nonstop_tsc cpuid aperfmperf tsc_known
                              _freq pni pclmulqdq dtes64 monitor ds_cpl vmx smx 
                              est tm2 ssse3 sdbg fma cx16 xtpr pdcm pcid sse4_1 
                              sse4_2 x2apic movbe popcnt tsc_deadline_timer aes 
                              xsave avx f16c rdrand lahf_lm abm 3dnowprefetch cp
                              uid_fault epb ssbd ibrs ibpb stibp ibrs_enhanced t
                              pr_shadow flexpriority ept vpid ept_ad fsgsbase ts
                              c_adjust bmi1 avx2 smep bmi2 erms invpcid rdseed a
                              dx smap clflushopt clwb intel_pt sha_ni xsaveopt x
                              savec xgetbv1 xsaves split_lock_detect user_shstk 
                              avx_vnni dtherm ida arat pln pts hwp hwp_notify hw
                              p_act_window hwp_epp hwp_pkg_req hfi vnmi umip pku
                               ospke waitpkg gfni vaes vpclmulqdq rdpid movdiri 
                              movdir64b fsrm md_clear serialize arch_lbr ibt flu
                              sh_l1d arch_capabilities ibpb_exit_to_user
Virtualization features:      
  Virtualização:              VT-x
Caches (sum of all):          
  L1d:                        352 KiB (10 instances)
  L1i:                        576 KiB (10 instances)
  L2:                         6,5 MiB (4 instances)
  L3:                         12 MiB (1 instance)
NUMA:                         
  Nó(s) de NUMA:              1
  CPU(s) de nó0 NUMA:         0-11
Vulnerabilities:              
  Gather data sampling:       Not affected
  Indirect target selection:  Not affected
  Itlb multihit:              Not affected
  L1tf:                       Not affected
  Mds:                        Not affected
  Meltdown:                   Not affected
  Mmio stale data:            Not affected
  Reg file data sampling:     Mitigation; Clear Register File
  Retbleed:                   Not affected
  Spec rstack overflow:       Not affected
  Spec store bypass:          Mitigation; Speculative Store Bypass disabled via 
                              prctl
  Spectre v1:                 Mitigation; usercopy/swapgs barriers and __user po
                              inter sanitization
  Spectre v2:                 Mitigation; Enhanced / Automatic IBRS; IBPB condit
                              ional; PBRSB-eIBRS SW sequence; BHI BHI_DIS_S
  Srbds:                      Not affected
  Tsa:                        Not affected
  Tsx async abort:            Not affected
  Vmscape:                    Mitigation; IBPB before exit to userspace
```

## 2. Decodificação da Topologia Híbrida (*Raptor Lake-U*)

O processador **13th Gen Intel Core i7-1355U** emprega arquitetura híbrida assimétrica em nó NUMA único (`0-11`), razão pela qual `10 núcleos` combinam-se em `12 CPUs lógicas` (`lscpu -e`):

| Tipo de Núcleo | Núcleos Físicos | CPUs Lógicas | SMT | Clock Máx. | Cache L1d / L1i | Cache L2 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **P-cores** (*Raptor Cove*) | 2 (`core 0, 1`) | 4 (`CPU 0–3`) | 2 *threads*/núcleo | 5,0 GHz | $2 \times 48\text{ KiB}$ / $2 \times 32\text{ KiB}$ | $2 \times 1{,}25\text{ MiB}$ |
| **E-cores** (*Gracemont*) | 8 (`core 2–9`) | 8 (`CPU 4–11`) | 1 *thread*/núcleo | 3,7 GHz | $8 \times 32\text{ KiB}$ / $8 \times 64\text{ KiB}$ | $2 \times 2{,}0\text{ MiB}$ (2 *clusters*) |
| **Total / Compartilhado** | **10 físicos** | **12 lógicas** | Híbrido (`2P+8E`) | Envelope 15 W (série U) | `352 KiB` / `576 KiB` | `6,5 MiB` + **L3 `12 MiB`** |

## 3. Diretrizes Implementadas na Plataforma (`RF-008`, `RNF-001`, `RNF-002`)

1. **Dimensionamento por núcleos físicos (`--workers 0` e ótimo empírico `--workers 9`):** `detect_physical_cpu_count()` e `recommend_parallel_workers()` em [subprocess_ns3_adapter.py](../../src/adapters/driven/subprocess_ns3_adapter.py) inspecionam `/sys/devices/system/cpu/cpu*/topology/` e limitam o *pool* automático (`--workers 0`) a `min(physical_cores, logical_cpus - 1)` (**`10` *workers*** no `i7-1355U`). Na varredura empírica de 22 corridas LPT da Sprint 5 ([sprint05.md](sprint05.md)), **`--workers 9`** atingiu o menor tempo de parede (`40,26 s`, *speedup* `2,56x` frente a `102,93 s` sequencial), superando `w = 10` (`42,64 s`, `2,41x`) e `w = 11` (`49,85 s`, `2,07x` — degradação de `23,8%` por contenção SMT nos 2 P-cores e pressão sobre os `12 MiB` de L3).
2. **Escalonamento LPT (*Longest Processing Time first*):** `build_lpt_dispatch_indices()` em [workload_scheduler.py](../../src/core/services/workload_scheduler.py) e `ExperimentOrchestrator` em [orchestrator.py](../../src/adapters/driving/orchestrator.py) despacham prioritariamente os cenários de maior custo de eventos ($N = 2000$, $T_{\text{app}} = 60\text{ s}$, `ADR`/`FIXED_SF12`), impedindo que corridas longas fiquem retidas em E-cores na cauda do lote (*straggler effect*) e preservando intacta a ordem determinística de retorno.
3. **Invariância estocástica vs. variância de `wall_clock_s`:** como P-cores e E-cores implementam a mesma ISA `x86_64` IEEE-754, o determinismo de `packets.csv` (**RNF-001**, **CA-002**) é estritamente invariante ao núcleo atribuído pelo kernel (`hfi`) e ao número de *workers*. Já `wall_clock_s` (`CT-002`) constitui métrica operacional sujeita ao escalonamento P/E e ao limite térmico da série `U` (*speedup* esperado de $5{,}5\times$ a $7{,}5\times$ frente a 1 corrida isolada em *boost* de 5,0 GHz).
4. **Caracterização para o Relatório Final SBC (14 páginas):** nas Seções 4/5 do artigo final, deve-se reportar explicitamente a execução das 1350 replicações em host `x86_64` com CPU híbrida **Intel Core i7-1355U** (10 núcleos físicos — 2P+8E / 12 *threads*, 12 MiB L3, ~15 GiB RAM, Ubuntu LTS), binário ns-3.48 compilado no perfil `optimized` (`AVX2`/`FMA`) e orquestração paralela LPT em processos independentes.

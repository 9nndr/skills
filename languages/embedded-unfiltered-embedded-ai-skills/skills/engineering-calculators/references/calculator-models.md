# Calculator models

Use Python 3.10 or newer. Each successful command emits one JSON object to standard output and exits with status 0. Invalid inputs and unsupported report formats exit with status 2. File I/O errors exit with status 1. Calculations use rational arithmetic. Nonintegral JSON results round to binary floating-point for display. Commands perform local computation and read only the files supplied as arguments.

Run the examples from the `engineering-calculators` skill directory. Use the command's `--help` for valid ranges and argument units.

| Command | Equation and output interpretation |
| --- | --- |
| `uart` | Actual baud = peripheral clock ÷ oversample ÷ divisor. Search legal divisors on the supplied grid from 1 through the maximum. The minimizer compares absolute baud error and chooses the lower divisor on a tie. Signed error in ppm = 10⁶ × (actual − target) ÷ target. The budget comparison covers quantization error. Include local and remote clock tolerance separately. Verify divider encodings, minimum legal divisors, sampling rules and rounding against the actual UART. |
| `timer` | Edge-aligned update frequency = clock ÷ ((PSC + 1) × (ARR + 1)). Search the legal prescaler range and evaluate the adjacent integer periods. Ties favor the longest period. Optional active-high duty uses the nearest whole compare tick, with ties rounded to even. A full-period compare may exceed the CCR field when ARR is at its maximum. Verify forced-output behavior, zero-duty semantics, update/preload, timer clocks, counter mode and any repetition counter. |
| `adc` | Ideal unipolar code = floor(input × 2ᴺ ÷ reference), saturated to 2ᴺ − 1 at full reference. LSB = reference ÷ 2ᴺ. Bins are lower-inclusive, upper-exclusive, with the upper endpoint included at full reference. Check the actual transfer function, source impedance, sampling time, input limits, offset and calibration. |
| `bus` | Transaction time = ((payload + overhead bytes) × clocks per byte + extra clocks) ÷ bus clock + inter-transaction gap. SPI assumes eight clocks per byte and one data lane. I2C assumes nine clocks per byte including ACK or NACK. Include address/command bytes in overhead and account for turnaround, clock stretching, CS gaps and start/stop timing explicitly. Payload throughput is payload bytes ÷ transaction time. Waveform timing and electrical compliance require separate evidence. |
| `power` | Average current = Σ(duration × current) ÷ total time. Capacity consumed = Σ(ms × mA) ÷ 3,600,000 in mAh. Optional fixed voltage gives average power in mW and energy per cycle in mJ. Ideal life = usable mAh ÷ average mA in hours. Zero-current life is undefined and returns JSON `null`. Measure states at the battery input for a life estimate and include regulator losses, modem attach retries, leakage, peak brownout, temperature/aging derating and self-discharge as applicable. |
| `divider` | Effective lower resistor is Rlower in parallel with Rload, when supplied. Output voltage equals input × effective lower resistance ÷ total series resistance. Source current is input ÷ total. Verify resistor tolerance, measurement/source impedance, transient behavior and ADC sample loading. |
| `buffer` | Minimum usable capacity = ceil(burst bytes + arrival byte rate × blackout seconds). Add bytes reserved by the ring representation for allocated capacity. Include worst-case interrupt masking and consumer stalls. Verify the consumer can catch up before the next blackout and separately budget framing, DMA alignment and watermarks. |
| `checksum` | Stream local bytes using standard CRC-32 (IEEE, as in ZIP). Output is byte count and eight lowercase hexadecimal digits. The CRC covers the exact file bytes including padding. Match algorithm, initialization, byte ordering and covered region against firmware requirements. Use authenticated integrity for update acceptance. |
| `sections` | Subtract baseline section sizes from candidate sizes in two decimal GNU `size -A -d` captures, with absent sections treated as zero. Use one ELF report per file. Limits are 8 MiB total, 64 KiB per line, 32,768 section rows and 20 decimal digits per number. The total includes sections shown by GNU size such as debug sections and may include virtual sections. Derive Flash and RAM occupancy from program headers, linker region assignments, padding and copy/zero tables separately. |

## Examples

```sh
python3 scripts/calculate.py uart --clock-hz 48000000 --baud 115200 \
  --oversample 16 --max-divisor 4095 --divisor-step-denominator 16 --max-error-ppm 5000

python3 scripts/calculate.py timer --clock-hz 48000000 --frequency-hz 1000 \
  --max-prescaler 65535 --max-arr 65535 --duty-percent 25

python3 scripts/calculate.py power --state 100,50 --state 9900,0.02 \
  --voltage-v 3.6 --capacity-mah 1000

arm-none-eabi-size -A -d baseline.elf > baseline.size
arm-none-eabi-size -A -d candidate.elf > candidate.size
python3 scripts/calculate.py sections baseline.size candidate.size
```

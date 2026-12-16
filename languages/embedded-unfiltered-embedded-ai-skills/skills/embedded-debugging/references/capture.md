# Correlating firmware and bench evidence

- Set up a known common transition such as a GPIO event visible to both capture systems. Use two synchronization events when measuring drift. Record trigger position, sample rate, bandwidth, probe attenuation, skew and any inferred timestamp uncertainty.
- Use an oscilloscope for supply integrity, edge rates, thresholds and contention. Use a logic analyzer for longer sequences and decoded transactions. Capture the receiver pins and a shared reference when possible. Use appropriate isolated or differential measurement when ordinary probe grounding is unsafe.
- Log image ID, board revision and reset flags before clearing them. In ISR or pre-crash code, prefer fixed-size in-memory events or a low-overhead marker. Record overruns and note when logging is enabled.
- For UART DMA, capture the wire and decoded frame near corruption. Compare the DMA remaining count, wrap events, error flags, software consumer index, cache maintenance and buffer contents at the same boundary. Confirm the device's idle/flag sequencing in the matching manual.
- For SPI flash, capture chip select, clock and both data lines. Check clock polarity and phase, chip-select setup and hold, command and dummy cycles, the supply and busy/power state. Cross-check controller receive state with the first incorrect wire bit.
- Preserve baseline and failed captures with acquisition settings. Use the same workload for a targeted fix and vary the factor that first violated the interface contract.

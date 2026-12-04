# SillyScope debugging log

December 3–4, 2026

I wanted to show **SCOPE** on the LCD and see a button press on my PC. I broke that into smaller tests so I could tell what was happening at each step.

## Building and flashing

I started with simulated data to make sure the Python plot could update on its own. On the firmware side, I checked which project copy CubeIDE was building, restored the missing STM32 HAL CRC files, and added my app and driver folders to the build. That taught me the difference between giving the compiler a path to a header and actually compiling the source file that defines the function. Once the build passed, ST-LINK verified the flash, and I used the debugger to confirm the code reached the LCD setup.

## Testing the LCD with a multimeter

I tried stripes with ADC DMA disabled, then used the controller's all-pixels-on command to take the bitmap and framebuffer out of the test. On the hardware side, I measured about **3.3 V at the LCD** and checked continuity on the clock, data, reset, and data/command wires with power off.

My favorite test was slowing chip select down enough to see it on a multimeter. I made the firmware toggle it every three seconds and watched the voltage alternate at the LCD connector. That confirmed the code reached the test loop and the signal made it to the display. The continuity checks told me the SPI wires were connected, and the chip-select test showed me what an actual changing signal looked like at the other end.

## Testing the PC receiver

To test the serial link on its own, I bypassed the LCD and ADC and sent a repeating pulse from the STM32 over UART. Seeing CH1 switch between 0 and 4095 in Python confirmed that the board, serial receiver, and plot were working together. The simulated plot was my first check. Seeing a signal from the board was the one I was waiting for.

I left the LCD and the live button test open, but I learned a lot about turning a vague symptom into something I could measure. The most satisfying part was seeing how far I could get with a multimeter and a few lines of test code.

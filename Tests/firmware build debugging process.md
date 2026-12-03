# SillyScope firmware build log

**December 3, 2026.** The Python receiver was already plotting simulated data. I wanted to try it with the Nucleo, but when I went looking for `SillyScope.elf`, the firmware folder had no build output yet. I opened the project in STM32CubeIDE and ran a Debug build.

**Missing CRC files.** The first build showed 17 errors. Several pointed into USB files, but the first error kept repeating: `stm32l4xx_hal_crc.h: No such file or directory`. I found the header in my local `STM32Cube_FW_L4_V1.18.2` installation. I also found it in my original `SillyScope` folder, which explained why I could see it on disk and still get the same error. Under **Properties → Resource → Location**, CubeIDE showed it was building `firmware-repo/Firmware`. I copied the `stm32l4xx_hal_crc` and `stm32l4xx_hal_crc_ex` headers and sources into that project's HAL `Inc` and `Src` folders. The next build got past CRC.

**Headers, then source files.** Next, `main.c` couldn't find `sillyscope_app.h`. I added `../app` and `../manual_drivers` to the **MCU/MPU GCC Compiler → Include paths** settings. That got `main.c` through compilation, but the linker then reported `undefined reference to sillyscope_app`, along with `disp_spi` and the ADC, CRC, and UART handle pointers. CubeIDE could now read the declarations, but it was still skipping the C files that defined them. I added both folders under **C/C++ General → Paths and Symbols → Source Location**. On the next build I could actually see `sillyscope_app.c`, `channel_data.c`, `channel_mgmt.c`, and the LCD driver being compiled.

**LCD pin names.** Once the app files were compiling, the errors pointed to GPIO names in `app/sillyscope_app.c`. I opened `Core/Inc/main.h` and checked what CubeMX had called each pin. I changed both the pin and port names in the app, including the reset sequence.

| In the app | In `main.h` | Pin |
| --- | --- | --- |
| `DISP_A0_` | `LCD_A0_` | PB1 |
| `SPI_CS_` | `LCD_CS_` | PB0 |
| `DISP_RST_` | `LCD_RST_` | PA3 |

**USB buffer.** The last red cross was on a `memcpy` call in `channel_data.c`. Hovering over it gave me the specific error: `UserRxBufferFS undeclared`. The buffer belongs to the USB interface in `USB_DEVICE/App/usbd_cdc_if.c`. I added its declaration just below the includes in `channel_data.c`:

```c
extern uint8_t UserRxBufferFS[];
```

I saved the edits in the project CubeIDE had open and rebuilt. The final build finished with **0 errors**. One detail worth remembering for the next build: the console also prints “0 errors” after `make clean`. The result I was looking for was the one after `make all`.

I stopped there for this session. Next up was flashing the NUCLEO-L432KC, checking for **SCOPE** on the LCD, and pressing REC to see whether the Python receiver picks up samples from the board.

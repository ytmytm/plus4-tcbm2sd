The Lands of Zador patched for TCBM2SD and Pi1551

by Maciej 'YTM/Elysium' Witkowiak

# Source

[Original disk and source](https://github.com/kosmonautdnb/TheLandsOfZador)

# Notes

[Download The Lands of Zador (D80)](../lands_of_zador.d80?raw=true)

PAL Plus/4, device 8.

```basic
LOAD"ZADOR",8
RUN
```

With Parobek Fastload use `/*` and `RUN`.

Press Return or fire at the title, start a new game and choose the difficulty.
When you see the password, wait for all eight dots to turn green.
Press and release **Fire on joystick 1**. You can still use passwords.

## Loader

I moved the temporary loader to `$0800–$09FF`. The KERNAL interrupt
was writing to `$07F6` and `$07FC–$07FD`, sometimes leaving a black
screen after the intro.

I loaded the first world in VICE with Pi1551 using the standard KERNAL,
the Parobek cartridge and the Parobek KERNAL. TCBMFAST loads `SP`, `SS`,
`LS`, `CORE`, `SF`, `S1` and `W1`.

## Tools

Python 3, ACME, Exomizer, c1541 (from VICE)

## Makefile

`make` checks the source D64 and builds `../lands_of_zador.d80`.
The build checks the original Exomizer SFX before adding the loader.

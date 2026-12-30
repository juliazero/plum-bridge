# PLUM Bridge

A lightweight, Polish-controller-oriented Tasmota firmware for ESP8266 and
ESP8285 serial bridges, including support for the PLUM ecoNET status interface.

The bridge provides transparent TCP/UART transport for applications such as
[PyPlumIO](https://github.com/denpamusic/PyPlumIO). When no TCP client is
connected, it can answer supported ecoNET status/version requests locally.
It is not a replacement for the boiler controller or its safety functions.

## Firmware

Download a matching language from [Releases](https://github.com/juliazero/plum-bridge/releases).
Each release includes a BIN and compressed BIN.GZ for each available Tasmota
locale, SHA256 checksums, and corresponding patched source code.

The project currently targets the 1 MiB ESP8266/ESP8285 configuration.
Back up your existing firmware and configuration before installing. Use an
appropriate electrical interface for your controller. Do not connect
RS-485 differential signals directly to ESP UART pins. Follow the
[Tasmota documentation](https://tasmota.github.io/docs/) for installation,
GPIO configuration and serial TCP bridge setup.

The serial settings must match the controller. The tested ecoMAX800 D2 setup
uses 115200 baud, 8N1. Configure the TCP bridge GPIOs for your hardware.
Only one TCP client is supported. Use the bridge on a trusted local network;
the TCP bridge is not an authenticated or encrypted service.

## Wi-Fi configuration

Use Tasmota's standard configuration interface and Wi-Fi Manager. No custom
Wi-Fi provisioning protocol or automatic device updates are added. The
firmware does not implement writing Wi-Fi settings from the PLUM panel.
The Tasmota WifiManager fallback can be configured with WifiConfig 2;
the access point uses the device hostname and may be open.
Keep the device on a trusted network and secure its administrative access.

## Automated builds

GitHub Actions checks the latest stable Tasmota release every six hours.
It skips an upstream version when the corresponding PLUM Bridge release
already exists. A manual workflow run is also available.

- The upstream tag is resolved to one exact commit.
- Available languages are discovered from the upstream source.
- The patch must apply cleanly, and the native protocol tests must pass.
- All language builds and binary validation must succeed.
- A normal GitHub release is published only when all assets are present.
- A failed build never triggers an update on a device.

Firmware installation and OTA updates are always manual. CI results are
not a substitute for testing on actual hardware.

## Build locally

Clone the desired Tasmota release into an unmodified directory named
upstream, then run from this repository:

    python scripts/prepare.py upstream en_GB
    # Install the build tools specified in .github/workflows/build.yml.
    python -m pip install pioarduino
    cd upstream
    platformio run -e plum-bridge-native-test

Replace en_GB with another locale from upstream/tasmota/language.
Use the toolchain version specified in the workflow for the corresponding
release when reproducing a build.

To run the native tests from this repository after applying the patch:

    g++ -std=c++11 -Wall -Wextra -Werror -Iupstream/tasmota/include source/native-status-test.cpp -o plum-test
    ./plum-test

The bridge has been tested on an ESP8285 connected to an ecoMAX800 D2.
Automated builds are validated in CI; hardware compatibility is not
verified independently for every upstream release.

## License

GNU GPL v3 or later, in accordance with Tasmota. The original source
copyright notices are retained in the patch. Releases include the patched
upstream source and build configuration.

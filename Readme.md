# Mokka for macOS

Mokka 0.6 as a native app for Macs with Apple Silicon.

Mokka shows and edits motion capture data: markers, analog channels, force plates, events and video.
It reads C3D and other formats from Vicon, Motion Analysis, BTS, Codamotion, AMTI and Delsys.

This repository is a port of the original Mokka from the Biomechanical ToolKit (BTK).
The port uses Qt 6, VTK 9 and Qt Multimedia.

The port is largely AI-coded with Claude (Anthropic).
A person tested the app, but did not review all code changes line by line.

## Build and install

See [Packaging/macOS/README.md](Packaging/macOS/README.md).

## What is in this repository

- `Tools/Mokka` - the Mokka app
- `Code` - the BTK libraries that Mokka uses (file formats, filters, 3D and charts)
- `Packaging/macOS` - the build steps and the script that makes a self-contained app

## Original project

- Mokka and BTK: Arnaud Barré, 2009-2013
- Source: <https://github.com/Biomechanical-ToolKit/BTKCore> (Mokka was removed from it in 2014)
- Help: <https://biomechanical-toolkit.github.io/docs/Mokka/index.html>

## No warranty

This is a hobby port, provided as is.
It may contain bugs, and it has had no full code review.
Use it at your own risk. The authors are not liable for any damage or data loss.
Always check results against your original data before you use them in research.

## License

BSD 3-Clause. See [Copyright.txt](Copyright.txt).
The license also states that the software comes without any warranty.

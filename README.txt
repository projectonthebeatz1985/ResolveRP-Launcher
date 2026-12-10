RESOLVE RP LAUNCHER - STARTER BUILD
==================================

What is included
- Resolve RP branded Windows desktop launcher
- Play button that opens the FiveM protocol for cfx.re/join/plqyaa
- Discord button: https://discord.gg/resolverp
- Server status/player-count lookup using the Cfx.re server endpoint
- GitHub Releases update checker
- Settings screen for the GitHub repository used by update checks

Important setup notes
1. Install Python 3.10+ on a Windows 10/11 build computer.
2. Open this folder in File Explorer.
3. Double-click BUILD_WINDOWS.bat.
4. The packaged application will be created in the dist folder.

Update checking
Automatic checks are implemented, but they require a GitHub repository containing Releases.
Create a public repository for the launcher, publish versioned releases (for example v0.2.0),
then open Launcher Settings and enter owner/repository. The launcher checks the latest
GitHub Release and opens its release page when a newer version is available. It does not
silently replace executable files; the player chooses to open the release page.

Server status
The launcher queries the public Cfx.re endpoint for server code plqyaa. If Cfx.re changes
or rate-limits that endpoint, status may display as unavailable; the Play button still
uses the direct FiveM protocol and has the Cfx.re join URL as a browser fallback.

Before public distribution
- Test on a clean Windows 11 PC with GTA V and FiveM installed.
- Set up the GitHub Releases repository and enter it in Settings.
- Consider code signing the Windows executable to reduce SmartScreen warnings.
- Keep the launcher free of bundled GTA V/FiveM game files; players must install those
  through their official channels.

Version: 0.1.0

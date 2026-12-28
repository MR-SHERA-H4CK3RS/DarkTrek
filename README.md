# BlackTrack

BlackTrack is an educational toolkit with:
1. Public IPv4/IPv6 geolocation lookup.
2. A consent-based browser diagnostics page served locally on port `8080` and optionally exposed through ngrok.

## Features

- Neon-green terminal banner and menu.
- Public IP lookup with approximate ISP/network location details.
- Flask diagnostics server.
- Official ngrok JavaScript SDK installed as a **project-local npm dependency**.
- Visitor must review the notice and explicitly consent before sending diagnostics.
- Tunnel and local server are stopped when the diagnostics session ends.

## Requirements

- Python 3.9 or newer.
- Node.js 18 or newer and npm.
- An ngrok account and the user's own Authtoken for the tunnel feature.

The official ngrok JavaScript SDK publishes platform packages for Android ARM64/ARM, Linux, macOS, Windows and other listed targets. Actual availability depends on the platform/architecture combination; see the [official platform support table](https://www.npmjs.com/package/@ngrok/ngrok).

## Installation — Termux (Android)

```bash
pkg update && pkg upgrade -y
pkg install python git nodejs-lts -y
git clone https://github.com/MR-SHERA-H4CK3RS/BlackTrack.git
cd BlackTrack
pip install -r requirements.txt
npm install
python main.py
```

If `nodejs-lts` is not available in your Termux repository, try:

```bash
pkg install nodejs
```

## Installation — Linux / macOS

Install Python 3, Node.js 18+ and npm using your operating system's package manager or the official Node.js installer. Then:

```bash
git clone https://github.com/MR-SHERA-H4CK3RS/BlackTrack.git
cd BlackTrack
python3 -m pip install -r requirements.txt
npm install
python3 main.py
```

## Installation — Windows

Install Python 3 and Node.js 18+ (including npm), then open PowerShell in the cloned repository:

```powershell
py -m pip install -r requirements.txt
npm install
py main.py
```

## Run after installation

From the BlackTrack project directory:

```bash
python main.py
```

On systems where the command is `python3`:

```bash
python3 main.py
```

The first-time setup commands `pip install -r requirements.txt` and `npm install` install dependencies into the environment/project. They are not global BlackTrack-specific installations. npm places the ngrok SDK in this repository's `node_modules` directory and creates a local lockfile.

## ngrok setup

Create an ngrok account and copy your Authtoken from the ngrok dashboard. Choose **Browser Diagnostics** in BlackTrack and enter your own token when prompted. The token input is hidden and passed to the ngrok helper process through its environment; it is not written into source files.

Do not share your Authtoken or commit it to GitHub. Use the diagnostics page only with informed participants and stop the server when finished.

## Diagnostics collected

Only after the visitor actively accepts the notice and clicks the share button:
- Public IP address from the incoming connection.
- Battery percentage, if supported by the browser.
- Screen width and height.
- Browser User-Agent string.

The browser may not support the Battery Status API, so battery percentage can be unavailable. Browser type is inferred from the User-Agent and may not be perfectly reliable.

## IP lookup limitations

IP geolocation is approximate. It generally identifies an ISP/network registration area or gateway, not a person's exact address. Results depend on the third-party lookup provider and may be incomplete.

## Responsible use

Use this software only for educational purposes, with informed consent from participants and authorization for the systems and networks involved. Do not use it for covert tracking, deception, harassment, or unauthorized collection.

## License

MIT

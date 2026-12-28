// BlackTrack tunnel helper. The ngrok SDK is installed locally by `npm install`.
const ngrok = require("@ngrok/ngrok");

async function main() {
  const token = process.env.NGROK_AUTHTOKEN;
  const port = Number.parseInt(process.argv[2] || "8080", 10);

  if (!token) {
    throw new Error("NGROK_AUTHTOKEN was not provided by BlackTrack.");
  }
  if (!Number.isInteger(port) || port < 1 || port > 65535) {
    throw new Error("Invalid local server port.");
  }

  const listener = await ngrok.forward({
    addr: `127.0.0.1:${port}`,
    authtoken: token,
  });

  // This exact prefix is read by modules/diagnostics.py.
  console.log(`BLACKTRACK_URL=${listener.url()}`);

  let closing = false;
  const close = async () => {
    if (closing) return;
    closing = true;
    try {
      await listener.close();
    } catch (error) {
      // The process is exiting; no token or sensitive configuration is printed.
    }
    process.exit(0);
  };

  process.stdin.resume();
  process.stdin.on("end", close);
  process.on("SIGINT", close);
  process.on("SIGTERM", close);
}

main().catch((error) => {
  const message = error && error.message ? error.message : String(error);
  console.error(`BLACKTRACK_ERROR=${message}`);
  process.exit(1);
});

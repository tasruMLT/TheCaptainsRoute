// Tiny static file server for Harbour Run, used by start.ps1 when Python is missing.
// Usage: node serve.js [port]
const http = require("http");
const fs = require("fs");
const path = require("path");

const root = __dirname;
const port = Number(process.argv[2]) || 8080;
const types = {
  ".html": "text/html",
  ".js": "text/javascript",
  ".css": "text/css",
  ".json": "application/json",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".ogg": "audio/ogg",
  ".glb": "model/gltf-binary",
  ".bin": "application/octet-stream",
};

http
  .createServer((req, res) => {
    let file;
    try {
      file = path.join(root, decodeURIComponent(req.url.split("?")[0]));
    } catch {
      // A malformed percent-encoding ("%E0%A4%A") would otherwise throw and stop the whole server.
      res.writeHead(400);
      res.end("Bad request");
      return;
    }
    // Stay inside the game folder. The separator matters: a sibling folder
    // such as "TheCaptainsRoute-old" starts with the same text as root.
    const inside = file === root || file.startsWith(root + path.sep);
    // Never serve dot-files or dot-folders (.git, .vscode, .env and the like).
    const hidden = path.relative(root, file).split(path.sep).some((part) => part.startsWith("."));
    if (!inside || hidden) {
      res.writeHead(403);
      res.end("Forbidden");
      return;
    }
    if (req.method !== "GET" && req.method !== "HEAD") {
      res.writeHead(405, { Allow: "GET, HEAD" });
      res.end("Method not allowed");
      return;
    }
    if (file.endsWith(path.sep)) file = path.join(file, "index.html");
    fs.readFile(file, (err, data) => {
      if (err) {
        res.writeHead(404);
        res.end("Not found");
        return;
      }
      // no-cache: always revalidate, so edits to game.js show up on a normal reload.
      res.writeHead(200, {
        "Content-Type": types[path.extname(file)] || "application/octet-stream",
        "Cache-Control": "no-cache"
      });
      res.end(data);
    });
  })
  .listen(port, "127.0.0.1", () => console.log(`Serving Harbour Run on http://localhost:${port}`));
